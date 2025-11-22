from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Product, StockMovement, change_stock
from .serializers import ProductSerializer, StockMovementSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by('name')
    serializer_class = ProductSerializer

    @action(detail=True, methods=['post'])
    def adjust(self, request, pk=None):
        """
        Ajusta o estoque usando units ou packs.
        """
        product = self.get_object()
        data = request.data

        units = 0

        # se enviar units
        if 'units' in data:
            units = int(data['units'])

        # se enviar packs
        elif 'packs' in data:
            units = int(data['packs']) * product.unit_size

        else:
            return Response({"detail": "Envie units ou packs."}, status=400)

        # se a ação for remover
        if data.get('action') == "remove":
            units = -abs(units)

        try:
            updated = change_stock(product, units, kind=data.get('kind', 'ADJ'))
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)

        serializer = ProductSerializer(updated)
        return Response(serializer.data)


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer
