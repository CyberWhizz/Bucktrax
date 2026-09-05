import json

from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch, Q
from django.db.utils import IntegrityError
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Category, Subcategory, UserHiddenCategory
from .forms import CategoryForm, SubcategoryForm


# TODO
def dashboard(request):
    return render(request, "transactions/base.html")

def transactions(request):
    hidden_category_ids = UserHiddenCategory.objects.filter(
        user=request.user, category__isnull=False
    ).values_list("category_id", flat=True)
    hidden_subcategory_ids = UserHiddenCategory.objects.filter(
        user=request.user, subcategory__isnull=False
    ).values_list("subcategory_id", flat=True)

    user_categories = (
        Category.objects.filter(Q(user=request.user) | Q(user__isnull=True))
        .exclude(id__in=hidden_category_ids)
        .prefetch_related(
            Prefetch(
                "subcategories",
                queryset=Subcategory.objects.all(
                    ).filter(Q(user=request.user) | Q(user__isnull=True)
                    ).exclude(
                    id__in=hidden_subcategory_ids
                ).order_by("id")
            )
        )
    )

    user_expense_categories = user_categories.filter(
        type=Category.CategoryType.EXPENSE
        ).order_by("id")
    user_income_categories = user_categories.filter(
        type=Category.CategoryType.INCOME
        ).order_by("id")

    return render(
        request, 
        "transactions/transactions.html", 
        context={
            "expense_categories": user_expense_categories,
            "income_categories": user_income_categories,
            "category_form": CategoryForm(),
            "subcategory_form": SubcategoryForm()
        }
    )

    
def _create_item(user, data, model_form):
    model = model_form.Meta.model
    if hasattr(model, "type"):
        item = model(user=user, type=data.get("type"))
    else:
        item = model(user=user)
    form = model_form(data, instance=item)

    if form.is_valid():
        form.save()
        return JsonResponse({"id": item.id, "name": item.name})
    else:
        errors = [error for list in form.errors.values() for error in list]
        return JsonResponse({"errors": errors}, status=400)

@login_required
@require_POST
def create_category(request):
    try:
        data = json.loads(request.body)
    except json.decoder.JSONDecodeError:
        return JsonResponse(
            {"errors": ["Invalid request. Expected body values"]}, status=400)
    
    return _create_item(request.user, data, CategoryForm)

@login_required
@require_POST
def create_subcategory(request):
    try:
        data = json.loads(request.body)
    except json.decoder.JSONDecodeError:
        return JsonResponse(
            {"errors": ["Invalid request. Expected body values"]}, status=400)

    # Rename the field to match the model field for form validation
    category_id = data.pop("category_id", None)
    data["category"] = category_id

    try:
        int(category_id)
        category = Category.objects.get(id=category_id)
    except (ValueError, TypeError):
        return JsonResponse({"errors": ["Invalid category id"]}, status=400)
    except Category.DoesNotExist:
        return JsonResponse({"errors": ["The category does not exist"]}, status=404)

    if not category.is_default and request.user != category.user:
        return JsonResponse({"errors": ["The category does not exist"]}, status=404)

    return _create_item(request.user, data, SubcategoryForm)


def _delete_item(user, id, model):
    item_type = model.__name__.lower()

    try:
        item = model.objects.get(id=id)
    except model.DoesNotExist:
        return JsonResponse({"error": f"the {item_type} does not exist"}, status=404)
    
    is_hidden = UserHiddenCategory.objects.filter(**{item_type: item}).exists()
    if is_hidden:
        return JsonResponse({"errors": [f"The {item_type} is already hidden"]}, status=404)
        
    if item.is_default:
        UserHiddenCategory(user=user, **{item_type: item}).save()
    else:
        if user != item.user:
            return JsonResponse({"errors": [f"the {item_type} does not exist"]}, status=404)
        item.delete()
        
    return JsonResponse({"status": "ok"})

@login_required
@require_POST
def delete_category(request, id):
    return _delete_item(request.user, id, model=Category)

@login_required
@require_POST
def delete_subcategory(request, id):
    return _delete_item(request.user, id, model=Subcategory)


def _edit_item(request, id, model_form):
    data = json.loads(request.body)
    model = model_form.Meta.model
    item_level = model.__name__.lower()
    hidden_item = None

    try:
        item = model.objects.get(id=id)
    except model.DoesNotExist:
        return JsonResponse({"errors": [f"The {item_level} does not exist"]}, status=404)

    is_renamed = UserHiddenCategory.objects.filter(**{item_level: item}).exists()
    if is_renamed:
        return JsonResponse({"error": f"The {item_level} is already renamed"}, status=409)

    if hasattr(item, "type"):
        data["type"] = item.type
    else:
        data["category"] = item.category.id

    if item.is_default:
        # defaults are available to all users and 
        # they should not be touched so we create a custom one instead
        hidden_item = UserHiddenCategory(user=request.user, **{item_level: item})

        if hasattr(item, "type"):
            item = item.clone_for(request.user)
        else:
            item = model(user=request.user)
    else:
        if item.user != request.user:
            return JsonResponse({"errors": [f"The {item_level} does not exist"]}, status=404)

    form = model_form(data, instance=item)
    if form.is_valid():
        if hidden_item:
            hidden_item.save()
        form.save()
        return JsonResponse({"status": "ok"})
    else:
        errors = [error for list in form.errors.values() for error in list]
        return JsonResponse({"errors": errors}, status=400)

@login_required
@require_POST
def edit_category(request, id):
    return _edit_item(request, id, CategoryForm)

@login_required
@require_POST
def edit_subcategory(request, id):
    return _edit_item(request, id, SubcategoryForm)
