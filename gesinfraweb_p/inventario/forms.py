from django import forms
from .models import Equipo

class EquipoForm(forms.ModelForm):
    class Meta:
        model = Equipo
        fields = ['numero_inventario', 'descripcion', 'precio_adquisicion']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'numero_inventario': forms.TextInput(attrs={'class': 'form-control'}),
            'precio_adquisicion': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
        labels = {
            'numero_inventario': 'Número de Inventario',
            'descripcion': 'Descripción del Equipo',
            'precio_adquisicion': 'Precio de Adquisición ($)',
        }