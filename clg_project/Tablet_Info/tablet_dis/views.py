from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.utils.translation import get_language, gettext as _
from django.db.models import Q
from .models import Tablet
from .forms import TabletSearchForm
from .scraper import scrape_tablet_details

def home(request):
    # Handle language switching
    if 'language' in request.GET:
        response = redirect('home')
        response.set_cookie('django_language', request.GET['language'])
        return response
    
    form = TabletSearchForm()
    return render(request, 'tablet_dis/home.html', {'form': form})

def tablet_detail(request, name):
    lang = get_language()
    
    # Build AI prompt for display
    prompt = _('Benefits and side effects of "{name}"').format(name=name)

    # Try to find tablet in DB (search both English and Tamil names)
    tablet = Tablet.objects.filter(
        Q(name_en__iexact=name) | Q(name_ta__iexact=name)
    ).first()

    if not tablet:
        # Scrape data from API/fallback
        data = scrape_tablet_details(name)
        if data:
            try:
                tablet = Tablet.objects.create(**data)
                print(f"Created new tablet entry: {tablet.name_en}")
            except Exception as e:
                print(f"Error creating tablet: {e}")
                return render(request, 'tablet_dis/tablet_detail.html', {
                    'not_found': True,
                    'name': name,
                    'error': str(e),
                    'prompt': prompt
                })
        else:
            return render(request, 'tablet_dis/tablet_detail.html', {
                'not_found': True,
                'name': name,
                'prompt': prompt
            })

    return render(request, 'tablet_dis/tablet_detail.html', {
        'tablet': tablet,
        'prompt': prompt
    })

def autocomplete(request):
    query = request.GET.get('q', '').strip()
    lang = get_language()
    
    if len(query) < 2:
        return JsonResponse([], safe=False)

    # Search in both English and Tamil names
    tablets = Tablet.objects.filter(
        Q(name_en__icontains=query) | Q(name_ta__icontains=query)
    )[:10]

    if lang == "ta":
        suggestions = [tablet.name_ta if tablet.name_ta else tablet.name_en for tablet in tablets]
    else:
        suggestions = [tablet.name_en for tablet in tablets]

    # Remove duplicates while preserving order
    unique_suggestions = []
    for suggestion in suggestions:
        if suggestion and suggestion not in unique_suggestions:
            unique_suggestions.append(suggestion)

    return JsonResponse(unique_suggestions, safe=False)