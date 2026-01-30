from django.db import models


class ServiceCategory(models.Model):
    """Категория услуг (Перевозки, Консалтинг, Таможенное оформление)"""
    name = models.CharField(max_length=200, verbose_name="Название категории")
    description = models.TextField(verbose_name="Описание", blank=True)
    order = models.IntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ['order']
        verbose_name = "Категория услуг"
        verbose_name_plural = "Категории услуг"

    def __str__(self):
        return self.name


class Service(models.Model):
    """Услуга (может быть основной или подуслугой)"""
    category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE,
                                 related_name='services', verbose_name="Категория")
    parent_service = models.ForeignKey('self', on_delete=models.CASCADE,
                                       null=True, blank=True,
                                       related_name='child_services',
                                       verbose_name="Родительская услуга")
    name = models.CharField(max_length=200, verbose_name="Название услуги")
    description = models.TextField(verbose_name="Описание", blank=True)
    order = models.IntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ['category__order', 'order']
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"

    def __str__(self):
        if self.parent_service:
            return f"{self.parent_service.name} → {self.name}"
        return f"{self.category.name} → {self.name}"

    @property
    def is_main_service(self):
        """Является ли услуга основной (без родителя)"""
        return self.parent_service is None

    @property
    def is_subservice(self):
        """Является ли услуга подуслугой"""
        return self.parent_service is not None

    def get_all_children(self):
        """Получить все дочерние услуги"""
        return self.child_services.all().order_by('order')