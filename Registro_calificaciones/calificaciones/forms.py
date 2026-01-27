from django import forms
from .models import RegistroCalificacion

class RegistroCalificacionForm(forms.ModelForm):
    class Meta:
        model = RegistroCalificacion
        fields = ['Usuario_Registro', 'Asignatura', 'Nota_Obtenida', 'Fecha_Evaluacion']
        widgets = {
            'Fecha_Evaluacion': forms.DateInput(attrs={'type': 'date'}),
            'Asignatura': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Matemáticas'}),
            'Nota_Obtenida': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'max': '20'}),
            'Usuario_Registro': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'Usuario_Registro': 'Usuario que registra',
            'Asignatura': 'Asignatura',
            'Nota_Obtenida': 'Nota Obtenida',
            'Fecha_Evaluacion': 'Fecha de Evaluación'
        }