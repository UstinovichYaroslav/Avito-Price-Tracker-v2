from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import SearchQuery, AdItem, Notification
from .forms import CustomUserCreationForm, SearchQueryForm
from .avito_parser import AvitoParser
from .tasks import check_search_query


class CustomLoginView(LoginView):
    template_name = 'registration/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = 'home'


class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'registration/signup.html'
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        response = super().form_valid(form)
        username = form.cleaned_data.get('username')
        password = form.cleaned_data.get('password1')
        user = authenticate(username=username, password=password)
        login(self.request, user)
        messages.success(self.request, 'Регистрация прошла успешно!')
        return response


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'monitoring/home.html')


@login_required
def dashboard(request):
    search_queries = SearchQuery.objects.filter(user=request.user)
    total_ads = AdItem.objects.filter(search_query__user=request.user).count()
    new_ads = AdItem.objects.filter(search_query__user=request.user, is_viewed=False).count()
    favorite_ads = AdItem.objects.filter(search_query__user=request.user, is_favorite=True).count()
    unread_notifications = Notification.objects.filter(user=request.user, is_read=False).count()

    context = {
        'search_queries': search_queries,
        'total_ads': total_ads,
        'new_ads': new_ads,
        'favorite_ads': favorite_ads,
        'unread_notifications': unread_notifications,
    }
    return render(request, 'monitoring/dashboard.html', context)


@login_required
def search_queries(request):
    queries = SearchQuery.objects.filter(user=request.user).annotate(
        new_ads_count=Count('ads', filter=Q(ads__is_viewed=False)),
        favorite_ads_count=Count('ads', filter=Q(ads__is_favorite=True)),
        total_ads_count=Count('ads')
    ).order_by('-created_at')
    
    return render(request, 'monitoring/search_queries.html', {'queries': queries})

@login_required
def create_search_query(request):
    if request.method == 'POST':
        form = SearchQueryForm(request.POST)
        if form.is_valid():
            search_query = form.save(commit=False)
            search_query.user = request.user
            search_query.save()
            
            # Временно отключаем фоновую задачу, пока не настроен Redis
            check_search_query.delay(search_query.id)
            
            messages.success(request, 'Поисковый запрос создан успешно!')
            return redirect('search_queries')
    else:
        form = SearchQueryForm()
    
    return render(request, 'monitoring/create_search_query.html', {'form': form})


@login_required
def edit_search_query(request, pk):
    search_query = get_object_or_404(SearchQuery, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = SearchQueryForm(request.POST, instance=search_query)
        if form.is_valid():
            form.save()
            messages.success(request, 'Поисковый запрос обновлен!')
            return redirect('search_queries')
    else:
        form = SearchQueryForm(instance=search_query)
    
    return render(request, 'monitoring/edit_search_query.html', {'form': form, 'search_query': search_query})


@login_required
def delete_search_query(request, pk):
    search_query = get_object_or_404(SearchQuery, pk=pk, user=request.user)
    
    if request.method == 'POST':
        search_query.delete()
        messages.success(request, 'Поисковый запрос удален!')
        return redirect('search_queries')
    
    return render(request, 'monitoring/delete_search_query.html', {'search_query': search_query})


@login_required
def ads_list(request):
    ads = AdItem.objects.filter(search_query__user=request.user).order_by('-date_posted')
    
    # Фильтры
    query = request.GET.get('q', '')
    is_viewed = request.GET.get('viewed', '')
    is_favorite = request.GET.get('favorite', '')
    
    if query:
        ads = ads.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query)
        )
    
    if is_viewed == 'true':
        ads = ads.filter(is_viewed=True)
    elif is_viewed == 'false':
        ads = ads.filter(is_viewed=False)
    
    if is_favorite == 'true':
        ads = ads.filter(is_favorite=True)
    
    return render(request, 'monitoring/ads_list.html', {'ads': ads})


@login_required
def ad_detail(request, pk):
    ad = get_object_or_404(AdItem, pk=pk, search_query__user=request.user)
    
    # Помечаем как просмотренное
    if not ad.is_viewed:
        ad.is_viewed = True
        ad.save()
    
    return render(request, 'monitoring/ad_detail.html', {'ad': ad})


@login_required
def toggle_favorite(request, pk):
    ad = get_object_or_404(AdItem, pk=pk, search_query__user=request.user)
    ad.is_favorite = not ad.is_favorite
    ad.save()
    
    return JsonResponse({'is_favorite': ad.is_favorite})


@login_required
def notifications(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    unread_count = notifications.filter(is_read=False).count()
    
    # Помечаем все как прочитанные
    notifications.filter(is_read=False).update(is_read=True)
    
    context = {
        'notifications': notifications,
        'unread_notifications': unread_count,
    }
    return render(request, 'monitoring/notifications.html', context)


@login_required
def check_search_now(request, pk):
    search_query = get_object_or_404(SearchQuery, pk=pk, user=request.user)
    
    # Теперь это работает!
    check_search_query.delay(search_query.id)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True, 
            'message': 'Поиск запущен! Результаты появятся через несколько секунд.'
        })
    else:
        messages.success(request, 'Поиск запущен в фоновом режиме.')
        return redirect('search_queries')
