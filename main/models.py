from django.db import models


# Класс самой позиции
class Position(models.Model):
    brand = models.CharField(max_length=100, verbose_name='Бренд', blank=True)
    type = models.CharField(max_length=50, verbose_name='Тип машины', blank=True)
    model = models.CharField(max_length=100, verbose_name='Модель', blank=True)
    original_article = models.CharField(max_length=50, verbose_name='Оригинальный артикул', blank=True)
    count = models.CharField(max_length=50, verbose_name='Колличество на машине', blank=True)
    element = models.CharField(max_length=255, verbose_name='Элемент ХС', blank=True)
    code_1c = models.CharField(max_length=100, verbose_name='Код 1С', blank=True)
    article_1c = models.CharField(max_length=100, verbose_name='Артикул 1С', blank=True)
    active = models.BooleanField(default=False, verbose_name='Актив')
    analogues = models.TextField(blank=True, verbose_name='Аналоги')
    comment = models.TextField(blank=True, verbose_name='Комментарий')

    
    def __str__(self):
        return self.element
    
    def get_absolute_url(self):
        return f'/position/{self.id}'

    class Meta:
        verbose_name = 'Позиция'
        verbose_name_plural = 'Позиции'


# Класс нужен для того, чтобы привязать к модели несколько фотографий
class PositionImage(models.Model):
    position = models.ForeignKey(Position, on_delete=models.CASCADE, related_name='images', verbose_name='Позиция')
    image = models.ImageField(upload_to='photos/%d/%m/%Y/', verbose_name='Изображение')
    is_main = models.BooleanField(default=False, verbose_name='Основное')

    def __str__(self):
        return f'Изображение для {self.position}'
    
    class Meta:
        verbose_name = 'Изображение'
        verbose_name_plural = 'Изображения'


# Размеры у позиции
class Sizes(models.Model):
    position = models.ForeignKey(Position, on_delete=models.CASCADE, related_name='sizes', verbose_name='Позиция')
    name = models.CharField(max_length=5, verbose_name='Наименование')
    size = models.CharField(max_length=7, verbose_name='Размер')

    def __str__(self):
        return f'{self.name}: {self.size}'
    
    class Meta:
        verbose_name = 'Размер'
        verbose_name_plural = 'Размеры'
