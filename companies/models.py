from django.db import models


class Employee(models.Model):
    name = models.CharField(max_length=200, verbose_name="ФИО")
    position = models.CharField(max_length=200, verbose_name="Должность", blank=True)
    photo = models.ImageField(upload_to='employees/photos/', verbose_name="Фотография", blank=True, null=True)
    order = models.IntegerField(default=0, verbose_name="Порядок отображения")

    class Meta:
        ordering = ['order', 'name']
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"

    def __str__(self):
        return self.name