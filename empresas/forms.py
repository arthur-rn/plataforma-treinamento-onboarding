from django import forms
import re
from .models import Empresa


class EmpresaIdentidadeVisualForm(forms.ModelForm):
    class Meta:
        model = Empresa
        fields = ['nome', 'logo', 'cor_primaria', 'cor_secundaria']
        labels = {
            'nome': 'Nome da Empresa',
            'logo': 'Logotipo da Empresa',
            'cor_primaria': 'Cor Primária (Hexadecimal)',
            'cor_secundaria': 'Cor Secundária (Hexadecimal)',
        }
        widgets = {
            'nome': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition text-sm font-medium',
                'placeholder': 'Ex: Minha Empresa',
            }),
            'logo': forms.ClearableFileInput(attrs={
                'class': 'w-full text-sm text-slate-500 file:mr-4 file:py-2.5 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 transition cursor-pointer',
                'accept': 'image/*',
            }),
            'cor_primaria': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition font-mono text-sm uppercase',
                'placeholder': '#2563EB',
                'maxlength': '7',
            }),
            'cor_secundaria': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition font-mono text-sm uppercase',
                'placeholder': '#1E40AF',
                'maxlength': '7',
            }),
        }

    def clean_cor_primaria(self):
        cor = self.cleaned_data.get('cor_primaria', '').strip()
        if not re.match(r'^#[0-9a-fA-F]{6}$', cor):
            raise forms.ValidationError('Informe uma cor hexadecimal válida de 6 dígitos precedida de # (ex: #2563EB).')
        return cor.upper()

    def clean_cor_secundaria(self):
        cor = self.cleaned_data.get('cor_secundaria', '').strip()
        if not re.match(r'^#[0-9a-fA-F]{6}$', cor):
            raise forms.ValidationError('Informe uma cor hexadecimal válida de 6 dígitos precedida de # (ex: #1E40AF).')
        return cor.upper()