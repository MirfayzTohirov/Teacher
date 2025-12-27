from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Teacher
from .serializers import *
from rest_framework.viewsets import ModelViewSet
from rest_framework import serializers
from rest_framework.serializers import *


class LoginView(APIView):
    def post(self,request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                return Response({"message":"Username is incorrect!"}, status=status.HTTP_400_BAD_REQUEST)
            if not user.check_password(password):
                return Response({"message": "Password is incorrect!"}, status=status.HTTP_400_BAD_REQUEST)
            user_info = {
                "username":user.username,
                "email":user.email,
                "phone_number":user.phone_number,
            }
            if user.is_staff or user.is_superuser:
                role = 'admin'
            else:
                for staff in ['teacher','cook']:
                    related_obj = getattr(user,staff,None)
                    if related_obj:
                        role = staff
                        user_info.update({
                            "id":related_obj.id,
                            "full_name":related_obj.full_name,
                            "nationality": related_obj.nationality,
                            "salary": related_obj.salary,
                            "group_info": related_obj.group_info,
                            "id_series": related_obj.id_series,
                            "jshshir": related_obj.jshshir,
                            "birth_date": related_obj.birth_date,
                            "accepted_at": related_obj.accepted_at,
                            "avatar": related_obj.avatar.url if related_obj.avatar else None,
                        })
                        break
                    else:
                        role = None
            refresh = RefreshToken.for_user(user)
            return Response({
                "access":str(refresh.access_token),
                "refresh":str(refresh),
                "user":user_info,
                "role":role
            }, status=status.HTTP_200_OK)


class TeacherView(ModelViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message":"Teacher created",
                "teacher":serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response({"message":serializer.errors}, status.HTTP_400_BAD_REQUEST)

    def update(self, request, *args, **kwargs):
        teacher_instance = self.get_object()
        if 'password' in request.data:
            teacher_instance.user.set_password(request.data['password'])
        partial = kwargs.pop('partial', False)
        serializer = self.get_serializer(teacher_instance, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message":"Teacher updated",
                "teacher":serializer.data
            }, status=status.HTTP_200_OK)
        return Response({"message":serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, reauest, *args, **kwargs):
        teacher = self.get_objects()
        teacher.delete()
        return Response({
            "message":"Teacher deleted"
        }, status=status.HTTP_204_NO_CONTENT)








