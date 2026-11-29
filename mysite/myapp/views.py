from django.shortcuts import render
import requests
from django.http import HttpResponseRedirect
from bs4 import BeautifulSoup
from .models import Link

# Create your views here.

def scrape(request):
    if request.method == 'POST':
        site = request.POST.get('site', '').strip()

        # Empty box: reload the page without scraping
        if not site:
            return HttpResponseRedirect('/')

        # Add https:// if it was left out
        if not site.startswith(('http://', 'https://')):
            site = 'https://' + site

        # If the site can't be reached or refuses the request, reload
        try:
            headers = {'User-Agent': 'DjangoLearningScraper/1.0 (local practice project)'}
            page = requests.get(site, headers=headers, timeout=10)
            page.raise_for_status()
        except requests.RequestException as error:
            print(f'Could not scrape {site}: {error}')
            return HttpResponseRedirect('/')

        soup = BeautifulSoup(page.text, 'html.parser')

        for link in soup.find_all('a'):
            link_address = link.get('href')
            link_text = link.string
            Link.objects.create(address=link_address, name=link_text)

        return HttpResponseRedirect('/')

    data = Link.objects.all()
    return render(request, 'myapp/result.html', {'data': data})


def clear(request):
    Link.objects.all().delete()
    return render(request, 'myapp/result.html')