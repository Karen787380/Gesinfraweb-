from django import forms
from .models import Equipo, Mantenimiento, Red

class EquipoForm(forms.ModelForm):
    class Meta:
        model = Equipo
        fields = '__all__'
        widgets = {
            'fecha_adquisicion': forms.DateInput(attrs={'type': 'date'}),
            'especificaciones': forms.Textarea(attrs={'rows': 3}),
        }

class MantenimientoForm(forms.ModelForm):
    class Meta:
        model = Mantenimiento
        fields = '__all__'
        widgets = {
            'fecha_mantenimiento': forms.DateInput(attrs={'type': 'date'}),
            'fecha_proximo_mantenimiento': forms.DateInput(attrs={'type': 'date'}),
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'tecnico': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del técnico'}),
        }

class RedForm(forms.ModelForm):
    class Meta:
        model = Red
        fields = '__all__'