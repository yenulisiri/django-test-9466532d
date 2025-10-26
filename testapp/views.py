from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer
from rest_framework import permissions
from django.db import IntegrityError
from decimal import Decimal, InvalidOperation

class CalculationAPIView(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def post(self, request):
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            try:
                expression = serializer.validated_data['expression']
                try:
                    result = eval(expression)
                    result = Decimal(result)
                except (SyntaxError, NameError, TypeError, ZeroDivisionError, InvalidOperation) as e:
                     return Response({"error": f"Invalid calculation: {e}"}, status=status.HTTP_400_BAD_REQUEST)
                    
                serializer.validated_data['result'] = result
                if request.user.is_authenticated:
                    serializer.validated_data['user'] = request.user
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)

class CalculationDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_object(self, pk):
        try:
            return Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return None

    def get(self, request, pk):
        calculation = self.get_object(pk)
        if calculation:
            serializer = CalculationSerializer(calculation)
            return Response(serializer.data)
        return Response(status=status.HTTP_404_NOT_FOUND)

    def put(self, request, pk):
        calculation = self.get_object(pk)
        if not calculation:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = CalculationSerializer(calculation, data=request.data)
        if serializer.is_valid():
            try:
                expression = serializer.validated_data['expression']
                try:
                    result = eval(expression)
                    result = Decimal(result)
                except (SyntaxError, NameError, TypeError, ZeroDivisionError, InvalidOperation) as e:
                     return Response({"error": f"Invalid calculation: {e}"}, status=status.HTTP_400_BAD_REQUEST)

                serializer.validated_data['result'] = result
                if request.user.is_authenticated:
                    serializer.validated_data['user'] = request.user
                serializer.save()
                return Response(serializer.data)
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        calculation = self.get_object(pk)
        if not calculation:
            return Response(status=status.HTTP_404_NOT_FOUND)
        calculation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)