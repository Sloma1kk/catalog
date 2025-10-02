from django.shortcuts import render
from django.views.generic import DetailView
from .models import Position
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.core.cache import cache


class PositionDetailView(DetailView):
    model = Position
    template_name = 'main/position_detail.html'
    context_object_name = 'position'


def index(request):
    positions = Position.objects.all()
    context = {
        'positions': positions,
        'brands': Position.objects.exclude(brand__isnull=True).exclude(brand='').values_list('brand', flat=True).distinct().order_by('brand'),
        'types': Position.objects.exclude(type__isnull=True).exclude(type='').values_list('type', flat=True).distinct().order_by('type'),
        'models': Position.objects.exclude(model__isnull=True).exclude(model='').values_list('model', flat=True).distinct().order_by('model'),
        'original_articles': Position.objects.exclude(original_article__isnull=True).exclude(original_article='').values_list('original_article', flat=True).distinct().order_by('original_article'),
        'elements': Position.objects.exclude(element__isnull=True).exclude(element='').values_list('element', flat=True).distinct().order_by('element'),
    }
    
    return render(request, 'main/base.html', context)

def result(request):
    cache_key = f'positions_{request.GET.urlencode()}'
    positions = cache.get(cache_key)
    filters = {}
    filter_queryset = Position.objects.all()
    brand_values = []

    if not positions:
        positions = Position.objects.all()
        filters = {}

        # Бренд
        brand_values = request.GET.getlist('brand')
        if brand_values:
            positions = positions.filter(brand__in=brand_values)
            filters['brand'] = brand_values

        # Тип машины
        type_values = request.GET.getlist('type')
        if type_values:
            positions = positions.filter(type__in=type_values)
            filters['type'] = type_values

        # Модель
        model_values = request.GET.getlist('model')
        if model_values:
            positions = positions.filter(model__in=model_values)
            filters['model'] = model_values

        # Артикул
        article_values = request.GET.getlist('original_article')
        if article_values:
            positions = positions.filter(original_article__in=article_values)
            filters['original_article'] = article_values

        # Элемент ХС
        element_values = request.GET.getlist('element')
        if element_values:
            positions = positions.filter(element__in=element_values)
            filters['element'] = element_values

        # Актив
        active_values = request.GET.getlist('active')
        if active_values:
            active_bools = []
            for val in active_values:
                if val == 'true':
                    active_bools.append(True)
                if val == 'false':
                    active_bools.append(False)
            if active_bools:
                positions = positions.filter(active__in=active_bools)
            filters['active'] = active_values

        # Получаем доступные опции для фильтров
        if brand_values:
            filter_queryset = filter_queryset.filter(brand__in=brand_values)

        cache.set(cache_key, positions, timeout=300) # Кеширование на 5 минут
    else:
        # Если данные из кэша, все равно нужно получить filters из request
        brand_values = request.GET.getlist('brand')
        type_values = request.GET.getlist('type')
        model_values = request.GET.getlist('model')
        article_values = request.GET.getlist('original_article')
        element_values = request.GET.getlist('element')
        active_values = request.GET.getlist('active')
        
        # Заполняем filters для контекста
        if brand_values:
            filters['brand'] = brand_values
            filter_queryset = filter_queryset.filter(brand__in=brand_values)
        if type_values:
            filters['type'] = type_values
        if model_values:
            filters['model'] = model_values
        if article_values:
            filters['original_article'] = article_values
        if element_values:
            filters['element'] = element_values
        if active_values:
            filters['active'] = active_values

    # Пагинация
    paginator = Paginator(positions, 25) # 25 записей на страницу
    page_number = request.GET.get('page')

    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    
    context = {
        'positions': page_obj,
        'page_obj': page_obj,
        'filters': filters,
        'brands': Position.objects.exclude(brand__isnull=True).exclude(brand='').values_list('brand', flat=True).distinct().order_by('brand'),
        'types': filter_queryset.exclude(type__isnull=True).exclude(type='').values_list('type', flat=True).distinct().order_by('type'),
        'models': filter_queryset.exclude(model__isnull=True).exclude(model='').values_list('model', flat=True).distinct().order_by('model'),
        'original_articles': Position.objects.exclude(original_article__isnull=True).exclude(original_article='').values_list('original_article', flat=True).distinct().order_by('original_article'),
        'elements': Position.objects.exclude(element__isnull=True).exclude(element='').values_list('element', flat=True).distinct().order_by('element'),
    }
    return render(request, 'main/result.html', context)

@cache_page(60 * 15)  # Кэшируем на 15 минут
def search_suggestions(request):
    positions = Position.objects.values(
        'id', 'brand', 'type', 'model', 'original_article', 'article_1c', 'element', 'analogues'
    )

    data = []
    for position in positions:
        # Строка для поиска: артикулы + аналоги
        search_string = f"{position['original_article']} {position['article_1c']} {position['analogues'] or ''}".strip()
        if not search_string:
            continue  # пропускаем пустые
        data.append({
            'id': position['id'],
            'article': position['original_article'],
            'article_1c': position['article_1c'],
            'element': position['element'],
            'analogues': position['analogues'],
            'search_string': search_string
        })

    return JsonResponse(data, safe=False)

def get_filter_options(request):
    """Возвращает доступные опции для фильтров на основе выбранных значений"""
    selected_brands = request.GET.getlist('brands[]', [])
    selected_types = request.GET.getlist('types[]', [])
    
    # Базовый queryset
    queryset = Position.objects.all()
    
    # Применяем фильтры если они выбраны
    if selected_brands:
        queryset = queryset.filter(brand__in=selected_brands)
    if selected_types:
        queryset = queryset.filter(type__in=selected_types)
    
    # Получаем уникальные значения
    brands = queryset.exclude(brand__isnull=True).exclude(brand='').values_list('brand', flat=True).distinct().order_by('brand')
    types = queryset.exclude(type__isnull=True).exclude(type='').values_list('type', flat=True).distinct().order_by('type')
    models = queryset.exclude(model__isnull=True).exclude(model='').values_list('model', flat=True).distinct().order_by('model')
    
    return JsonResponse({
        'brands': list(brands),
        'types': list(types),
        'models': list(models),
    })

def get_models_by_filters(request):
    """Возвращает модели на основе выбранных брендов и типов"""
    selected_brands = request.GET.getlist('brands[]', [])
    selected_types = request.GET.getlist('types[]', [])
    
    queryset = Position.objects.all()
    
    if selected_brands:
        queryset = queryset.filter(brand__in=selected_brands)
    if selected_types:
        queryset = queryset.filter(type__in=selected_types)
    
    models = queryset.exclude(model__isnull=True).exclude(model='').values_list('model', flat=True).distinct().order_by('model')
    
    return JsonResponse({
        'models': list(models),
    })
