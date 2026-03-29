from rest_framework import serializers
from .models import Customer, Product, Order, OrderItem
from django.contrib.auth.models import User

# =========================
# USER (SELLER)
# =========================
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


# =========================
# CUSTOMER
# =========================
class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'


# =========================
# PRODUCT
# =========================
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'


# =========================
# ORDER ITEM
# =========================
class OrderItemSerializer(serializers.ModelSerializer):
    # Para GET (mostrar produto completo)
    product = ProductSerializer(read_only=True)

    # Para POST (enviar só o ID)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    total_price = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_id', 'quantity', 'price', 'total_price']

    def get_total_price(self, obj):
        return obj.get_total_price()


# =========================
# ORDER
# =========================
class OrderSerializer(serializers.ModelSerializer):
    # GET (detalhado)
    customer = CustomerSerializer(read_only=True)
    seller = UserSerializer(read_only=True)
    items = OrderItemSerializer(many=True)

    # POST (envia IDs)
    customer_id = serializers.PrimaryKeyRelatedField(
        queryset=Customer.objects.all(),
        source='customer',
        write_only=True
    )

    # pega automaticamente o usuário do JWT
    seller = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Order
        fields = [
            'id',
            'customer',
            'customer_id',
            'seller',
            'status',
            'created_at',
            'updated_at',
            'total',
            'items'
        ]

    def create(self, validated_data):
        items_data = validated_data.pop('items')

        order = Order.objects.create(**validated_data)

        total = 0

        for item_data in items_data:
            product = item_data['product']
            quantity = item_data['quantity']
            price = item_data['price']

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=price
            )

            total += quantity * price

        order.total = total
        order.save()

        return order