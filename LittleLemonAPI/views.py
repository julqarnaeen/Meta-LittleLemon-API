from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.contrib.auth.models import User, Group
from .models import Category, MenuItem, Cart, Order, OrderItem
from .serializers import CategorySerializer, MenuItemSerializer, CartSerializer, OrderSerializer, UserSerializer
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

class IsManager(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.groups.filter(name='Manager').exists()

class IsDeliveryCrew(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.groups.filter(name='Delivery Crew').exists()

class CategoriesView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        return [IsAdminUser()]

class MenuItemsView(generics.ListCreateAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    search_fields = ['category__title', 'title']
    ordering_fields = ['price', 'inventory']

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        return [IsAdminUser()]

class SingleMenuItemView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        if self.request.method == 'PATCH':
            return [IsManager() | IsAdminUser()]
        return [IsAdminUser()]

class GroupViewSet(generics.ListCreateAPIView):
    serializer_class = UserSerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminUser() | IsManager()]
        return [IsAdminUser()]

    def get_queryset(self):
        return User.objects.filter(groups__name='Manager')

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            if request.user.is_superuser:
                group, created = Group.objects.get_or_create(name='Manager')
                group.user_set.add(user)
                return Response({'message': 'User added to the manager group'}, status=status.HTTP_201_CREATED)
            elif request.user.groups.filter(name='Manager').exists():
                group, created = Group.objects.get_or_create(name='Delivery Crew')
                group.user_set.add(user)
                return Response({'message': 'User added to the delivery crew'}, status=status.HTTP_201_CREATED)
        return Response({'error': 'error'}, status=status.HTTP_400_BAD_REQUEST)

class DeliveryCrewViewSet(generics.ListCreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsManager | IsAdminUser]

    def get_queryset(self):
        return User.objects.filter(groups__name='Delivery Crew')

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            crew, created = Group.objects.get_or_create(name='Delivery Crew')
            crew.user_set.add(user)
            return Response({'message': 'User added to the delivery crew'}, status=status.HTTP_201_CREATED)
        return Response({'error': 'error'}, status=status.HTTP_400_BAD_REQUEST)

class CartView(generics.ListCreateAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        Cart.objects.filter(user=self.request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class OrderView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.groups.filter(name='Manager').exists() or self.request.user.is_superuser:
            return Order.objects.all()
        elif self.request.user.groups.filter(name='Delivery Crew').exists():
            return Order.objects.filter(delivery_crew=self.request.user)
        return Order.objects.filter(user=self.request.user)

    def post(self, request, *args, **kwargs):
        cart_items = Cart.objects.filter(user=request.user)
        if not cart_items.exists():
            return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
        
        total = sum([item.price for item in cart_items])
        import datetime
        date = request.data.get('date', datetime.date.today().strftime('%Y-%m-%d'))
        order = Order.objects.create(
            user=request.user,
            total=total,
            date=date
        )
        
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                menuitem=item.menuitem,
                quantity=item.quantity,
                unit_price=item.unit_price,
                price=item.price
            )
        cart_items.delete()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

class SingleOrderView(generics.RetrieveUpdateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.groups.filter(name='Manager').exists() or self.request.user.is_superuser:
            return Order.objects.all()
        elif self.request.user.groups.filter(name='Delivery Crew').exists():
            return Order.objects.filter(delivery_crew=self.request.user)
        return Order.objects.filter(user=self.request.user)

    def patch(self, request, *args, **kwargs):
        order = self.get_object()
        if request.user.groups.filter(name='Manager').exists() or request.user.is_superuser:
            if 'delivery_crew' in request.data:
                crew_id = request.data['delivery_crew']
                crew_user = get_object_or_404(User, pk=crew_id)
                order.delivery_crew = crew_user
            if 'status' in request.data:
                order.status = request.data['status']
            order.save()
            return Response(OrderSerializer(order).data)
        elif request.user.groups.filter(name='Delivery Crew').exists():
            if 'status' in request.data:
                order.status = request.data['status']
                order.save()
            return Response(OrderSerializer(order).data)
        return Response(status=status.HTTP_403_FORBIDDEN)
