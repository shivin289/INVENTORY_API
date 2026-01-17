from django.db import transaction
from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from products.models import Product
from .models import Order, OrderItem
from .serializers import OrderCreateSerializer

class OrderCreateView(APIView):
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data["product_id"]
        quantity = serializer.validated_data["quantity"]

        user = User.objects.first()  # TEMP (auth later)

        try:
            with transaction.atomic():
                product = (
                    Product.objects
                    .select_for_update()
                    .get(id=product_id)
                )

                if product.stock < quantity:
                    return Response(
                        {"error": "Insufficient stock"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                product.stock -= quantity
                product.save()

                order = Order.objects.create(
                    user=user,
                    total_amount=product.price * quantity
                )

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )

            return Response(
                {"message": f"Order {order.id} created"},
                status=status.HTTP_201_CREATED
            )

        except Product.DoesNotExist:
            return Response(
                {"error": "Product not found"},
                status=status.HTTP_404_NOT_FOUND
            )
