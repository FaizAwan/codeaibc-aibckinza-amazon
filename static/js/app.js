// Add-to-cart: sends the product id to the Django endpoint and updates the badge.
document.querySelectorAll(".add-btn:not([disabled])").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const csrf = document.cookie.split("; ").find((c) => c.startsWith("csrftoken="));
    const res = await fetch("/cart/add/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrf ? csrf.split("=")[1] : "",
      },
      body: JSON.stringify({ product_id: Number(btn.dataset.id), quantity: 1 }),
    });
    const data = await res.json();
    if (data.ok) {
      document.getElementById("cart-count").textContent = data.cart_count;
    } else {
      alert(data.error || "Could not add to cart");
    }
  });
});