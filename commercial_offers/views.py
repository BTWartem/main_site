from django.shortcuts import render
from .models import CommercialOffer

def offers_list(request):
    offers = CommercialOffer.objects.all()
    return render(request, 'commercial_offers/offers.html', {'offers': offers})