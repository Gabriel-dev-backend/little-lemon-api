from rest_framework import serializers
from .models import MenuItem, Category, Cart, Order, OrderItem

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id','slug','title']

class MenuItemSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True,
    )
    class Meta:
        model = MenuItem
        fields = ['id','title','price','category','category_id','featured']

class CartSerializer(serializers.ModelSerializer):
    user = serializers.HiddenField(
        default=serializers.CurrentUserDefault()
    )
    menuitem = MenuItemSerializer(read_only=True)
    menuitem_id = serializers.PrimaryKeyRelatedField(
        queryset=MenuItem.objects.all(),
        source='menuitem',
        write_only=True,
    )
    class Meta:
        model = Cart
        fields = ['id','user','menuitem','menuitem_id','quantity','unit_price','price']
        read_only_fields = ['unit_price','price']

class OrderItemSerializer(serializers.ModelSerializer):
    menuitem = MenuItemSerializer(read_only=True)
    class Meta:
        model = OrderItem
        fields = ['id','menuitem','quantity','unit_price','price']
        read_only_fields = ['quantity', 'unit_price', 'price']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(
        source='orderitem_set',
        many=True,
        read_only=True
    )
    class Meta:
        model = Order
        fields = ['id', 'user', 'delivery_crew', 'status', 'items', 'total', 'date']
        read_only_fields = ['user', 'total', 'date']