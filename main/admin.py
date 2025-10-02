from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import reverse
from .models import *


# Настройка заголовков
admin.site.site_header = 'Каталог запчастей'
admin.site.site_title = 'Админка'
admin.site.index_title = 'Управление позициями'

class PositionImageInline(admin.TabularInline):
    model = PositionImage
    extra = 1


class PositionSizesInline(admin.TabularInline):
    model = Sizes
    extra = 1


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    inlines = [PositionImageInline, PositionSizesInline]
    save_on_top = True
    list_display = (
        'id', 
        'brand', 
        'type', 
        'model', 
        'original_article', 
        'count',
        'element', 
        'code_1c',
        'article_1c',
        'active',
        'short_analogues',
        'short_comment'
    )
    list_display_links = (
        'id', 
        'brand', 
        'type', 
        'model', 
    )
    search_fields = ('brand', 'type', 'model', 'original_article', 'element', 'code_1c', 'article_1c')
    list_filter = ('brand', 'type', 'element', 'active')
    
    change_form_template = 'admin/main/position/change_form.html'

    def short_analogues(self, obj):
        if obj.analogues:
            return obj.analogues[:25] + '...' if len(obj.analogues) > 25 else obj.analogues
        return '-'
    
    def short_comment(self, obj):
        if obj.comment:
            return obj.comment[:25] + '...' if len(obj.comment) > 25 else obj.comment
        return '-'
    
    short_analogues.short_description = 'Аналоги'
    short_comment.short_description = 'Комментарий'

    # кнопка при редактировании
    def response_change(self, request, obj):
        # обработка кнопки "сохранить и копировать"
        if '_saveandcopy' in request.POST:
            # сохраняем текущий объект
            self.message_user(request, 'Позиция успешно сохранена и скопирована.')

            # сохраняем ID оригинала
            original_id = obj.id

            # создаем копию объекта
            obj.pk = None
            obj.save()

            # копируем связанные размеры из оригинала
            original_obj = Position.objects.get(id=original_id)
            for size in original_obj.sizes.all():
                size.pk = None
                size.position = obj
                size.save()

            return HttpResponseRedirect(
                reverse('admin:main_position_change', args=[obj.pk])
            )
        return super().response_change(request, obj)
    
    # кнопка при добавлении нового объекта
    def response_add(self, request, obj, post_url_continue=None):
        # Обработка кнопки "Сохранить и копировать" при добавлении нового объекта
        if "_saveandcopy" in request.POST:
            self.message_user(request, "Позиция успешно сохранена и скопирована.")
            
            # Создаем копию объекта
            obj.pk = None
            obj.save()
            
            # Копируем связанные размеры
            for size in obj.sizes.all():
                size.pk = None
                size.position = obj
                size.save()
            
            return HttpResponseRedirect(
                reverse('admin:main_position_change', args=[obj.pk])
            )
        
        return super().response_add(request, obj, post_url_continue)

class PositionSizesAdmin(admin.ModelAdmin):
    list_display = ('position', 'name', 'size')
    save_on_top = True