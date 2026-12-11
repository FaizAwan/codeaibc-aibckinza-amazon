import json
from decimal import Decimal

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

PRODUCTS = [
    {"id": 1, "title": "Wireless Bluetooth Headphones - Noise Cancelling, Over-Ear", "price": "89.99", "rating": 4.5, "reviews": 1248, "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=400&fit=crop", "in_stock": True, "stock": 45},
    {"id": 2, "title": "Smart Watch Series 9 - Health & Fitness Tracker", "price": "199.00", "rating": 4.7, "reviews": 3421, "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&h=400&fit=crop", "in_stock": True, "stock": 23},
    {"id": 3, "title": "Portable Power Bank 20000mAh - Fast Charging", "price": "34.99", "rating": 4.3, "reviews": 892, "image": "https://images.unsplash.com/photo-1590834333615-992036669580?w=400&h=400&fit=crop", "in_stock": True, "stock": 156},
    {"id": 4, "title": "Mechanical Keyboard - RGB Backlit, Blue Switches", "price": "74.50", "rating": 4.6, "reviews": 567, "image": "https://images.unsplash.com/photo-1587829741301-1c7e9f7c4f4a?w=400&h=400&fit=crop", "in_stock": True, "stock": 78},
    {"id": 5, "title": "USB-C Hub 7-in-1 Multiport Adapter", "price": "42.00", "rating": 4.2, "reviews": 2134, "image": "https://images.unsplash.com/photo-1605312173803-10d907571425?w=400&h=400&fit=crop", "in_stock": False, "stock": 0},
    {"id": 6, "title": "Wireless Mouse - Ergonomic, Silent Click", "price": "24.99", "rating": 4.4, "reviews": 1876, "image": "https://images.unsplash.com/photo-1527864550417-7fd78190b5c5?w=400&h=400&fit=crop", "in_stock": True, "stock": 200},
]

PRODUCT_INDEX = {p["id"]: p for p in PRODUCTS}


def _cart(request):
    """Return the cart from the session as {product_id: quantity}."""
    return request.session.get("cart", {})


def home(request):
    """Render the product listing page with the current cart count."""
    cart_count = sum(_cart(request).values())
    return render(request, "index.html", {"products": PRODUCTS, "cart_count": cart_count})


def cart(request):
    """Show the cart contents and total."""
    cart_data = _cart(request)
    items = []
    total = Decimal("0.00")
    for pid, qty in cart_data.items():
        product = PRODUCT_INDEX.get(int(pid))
        if product:
            line_total = Decimal(product["price"]) * qty
            total += line_total
            items.append({"product": product, "qty": qty, "line_total": line_total})
    return render(request, "cart.html", {"items": items, "total": total})


@require_http_methods(["POST"])
def add_to_cart(request):
    """Add a product to the session cart. Accepts JSON or form data."""
    try:
        if request.content_type == "application/json":
            data = json.loads(request.body or "{}")
        else:
            data = request.POST
        product_id = int(data.get("product_id", 0))
        qty = int(data.get("quantity", 1))
    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({"error": "Invalid data"}, status=400)

    product = PRODUCT_INDEX.get(product_id)
    if not product:
        return JsonResponse({"error": "Product not found"}, status=404)
    if not product["in_stock"] or qty < 1:
        return JsonResponse({"error": "Item unavailable"}, status=400)

    cart_data = _cart(request)
    key = str(product_id)
    new_total = cart_data.get(key, 0) + qty
    if new_total > product["stock"]:
        return JsonResponse(
            {"error": f"Only {product['stock']} in stock"},
            status=400,
        )

    cart_data[key] = new_total
    request.session["cart"] = cart_data
    request.session.modified = True

    return JsonResponse({"ok": True, "cart_count": sum(cart_data.values())})