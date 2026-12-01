"""
Aplicativo Pydroid 3 - Processador Numérico + Gerador de Senha
Primeira aba: lógica completa de funilação + palavras
"""

from kivy.app import App
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.metrics import dp
import random
import string

# Ciclos
VOWELS = 'aeiou'
CONSONANTS = 'bcdfghjklmnpqrstvwxyz'

def process_number(num_str: str) -> str:
    """Processa o número segundo as regras de funilação e substituição de zero."""
    if not num_str or not num_str.isdigit():
        return "Número inválido"
    
    digits = list(num_str)
    running_sum = 0
    new_digits = []
    
    for d in digits:
        if d == '0':
            # 0 é substituído pelo adicional (soma) dos dígitos anteriores
            repl = str(running_sum % 10) if running_sum > 0 else '1'
            new_digits.append(repl)
            running_sum += int(repl)
        else:
            new_digits.append(d)
            running_sum += int(d)
    
    # Funilação: soma dos dígitos até unidade
    current = ''.join(new_digits)
    while len(current) > 1 or (current.isdigit() and int(current) > 9):
        current = str(sum(int(c) for c in current if c.isdigit()))
    
    return current

def transform_word(word: str) -> str:
    """Transforma a palavra segundo as regras de vogais e consoantes."""
    if not word:
        return ""
    n = len(word)
    result = []
    
    for char in word:
        lower = char.lower()
        is_upper = char.isupper()
        
        if lower in VOWELS:
            # Duas vezes anterior (-2) + uma à frente (+1) → líquido -1, vezes n
            idx = VOWELS.index(lower)
            new_idx = (idx - n) % len(VOWELS)
            new_char = VOWELS[new_idx]
            result.append(new_char.upper() if is_upper else new_char)
        elif lower in CONSONANTS:
            # Três à frente (+3) e uma retrocede (-1) → líquido +2, vezes n
            idx = CONSONANTS.index(lower)
            new_idx = (idx + 2 * n) % len(CONSONANTS)
            new_char = CONSONANTS[new_idx]
            result.append(new_char.upper() if is_upper else new_char)
        else:
            result.append(char)
    
    return ''.join(result)

def generate_password(processed_num: str, words_transformed: list) -> str:
    """Gera a senha: número (com retrocesso aleatório) + 2 primeiros resultados + lógica das palavras."""
    if not processed_num.isdigit():
        return "Erro no processamento"
    
    # Retrocesso aleatório nas etapas da lógica do número
    steps = random.randint(1, 5)
    retro = processed_num
    for _ in range(steps):
        retro = str(int(retro) + random.randint(1, 9)) if retro.isdigit() else retro
        if len(retro) > 1:
            retro = str(sum(int(c) for c in retro))
    
    # Monta a senha
    parts = [
        f"N{retro}",
        words_transformed[0] if len(words_transformed) > 0 else "X",
        words_transformed[1] if len(words_transformed) > 1 else "Y",
        "LOG" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    ]
    # Adiciona um pouco da terceira palavra transformada
    if len(words_transformed) > 2:
        parts.append(words_transformed[2][:3].upper())
    
    random.shuffle(parts)  # ordem levemente aleatória
    return '-'.join(parts)

class MainTab(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(10)
        self.spacing = dp(8)
        
        # Título
        self.add_widget(Label(
            text="[b]Processador Numérico + Gerador de Senha[/b]",
            markup=True,
            size_hint_y=None,
            height=dp(40),
            font_size='18sp'
        ))
        
        # Entrada do número
        num_box = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(5))
        num_box.add_widget(Label(text="Número:", size_hint_x=0.3))
        self.num_input = TextInput(
            multiline=False,
            input_filter='int',
            hint_text="Ex: 130 ou 11",
            size_hint_x=0.7
        )
        num_box.add_widget(self.num_input)
        self.add_widget(num_box)
        
        # Botão processar número
        self.btn_process = Button(
            text="Processar Número (Funilação)",
            size_hint_y=None,
            height=dp(48),
            background_color=(0.2, 0.6, 0.9, 1)
        )
        self.btn_process.bind(on_press=self.process_num)
        self.add_widget(self.btn_process)
        
        # Resultado do número
        self.result_num = Label(
            text="Resultado do número: —",
            size_hint_y=None,
            height=dp(40),
            font_size='16sp',
            color=(0.1, 0.5, 0.1, 1)
        )
        self.add_widget(self.result_num)
        
        # Separador
        self.add_widget(Label(text="─" * 40, size_hint_y=None, height=dp(20)))
        
        # Três palavras
        self.add_widget(Label(
            text="[b]Três palavras distintas:[/b]",
            markup=True,
            size_hint_y=None,
            height=dp(30)
        ))
        
        self.word_inputs = []
        for i in range(3):
            wbox = BoxLayout(size_hint_y=None, height=dp(45), spacing=dp(5))
            wbox.add_widget(Label(text=f"Palavra {i+1}:", size_hint_x=0.3))
            ti = TextInput(multiline=False, hint_text=f"Digite a palavra {i+1}")
            self.word_inputs.append(ti)
            wbox.add_widget(ti)
            self.add_widget(wbox)
        
        # Botão gerar senha
        self.btn_senha = Button(
            text="Gerar Senha Final",
            size_hint_y=None,
            height=dp(50),
            background_color=(0.1, 0.7, 0.3, 1)
        )
        self.btn_senha.bind(on_press=self.gerar_senha)
        self.add_widget(self.btn_senha)
        
        # Área de resultado da senha
        self.senha_label = Label(
            text="Senha: —",
            size_hint_y=None,
            height=dp(60),
            font_size='15sp',
            color=(0.8, 0.2, 0.2, 1),
            halign='left',
            valign='middle'
        )
        self.senha_label.bind(size=self.senha_label.setter('text_size'))
        self.add_widget(self.senha_label)
        
        # Área de detalhes (scroll)
        scroll = ScrollView(size_hint=(1, 1))
        self.detalhes = Label(
            text="Detalhes do processamento aparecerão aqui...",
            size_hint_y=None,
            text_size=(Window.width - dp(40), None),
            valign='top',
            markup=True
        )
        self.detalhes.bind(texture_size=self.detalhes.setter('size'))
        scroll.add_widget(self.detalhes)
        self.add_widget(scroll)
    
    def process_num(self, instance):
        num = self.num_input.text.strip()
        resultado = process_number(num)
        self.result_num.text = f"Resultado do número: [b]{resultado}[/b]"
        self.result_num.markup = True
        self.processed = resultado
        
        # Mostra passos
        self.detalhes.text = (
            f"[b]Processamento do número {num}:[/b]\n"
            f"→ Substituição de zeros pelo adicional anterior\n"
            f"→ Funilação até unidade\n"
            f"Resultado final: {resultado}"
        )
    
    def gerar_senha(self, instance):
        words = [w.text.strip() for w in self.word_inputs]
        
        # Validação
        if any(not w for w in words):
            self.senha_label.text = "Preencha as 3 palavras!"
            return
        if len(set(words)) < 3:
            self.senha_label.text = "As palavras devem ser distintas!"
            return
        if not hasattr(self, 'processed') or not self.processed.isdigit():
            self.senha_label.text = "Processe um número primeiro!"
            return
        
        # Transforma as palavras
        transformed = [transform_word(w) for w in words]
        
        # Gera senha
        senha = generate_password(self.processed, transformed)
        self.senha_label.text = f"Senha: [b]{senha}[/b]"
        self.senha_label.markup = True
        
        # Detalhes
        detalhes = "[b]Transformação das palavras:[/b]\n"
        for i, (orig, trans) in enumerate(zip(words, transformed), 1):
            detalhes += f"{i}. {orig} → {trans} (n={len(orig)})\n"
        detalhes += f"\n[b]Senha gerada:[/b] {senha}\n"
        detalhes += "(Número com retrocesso aleatório + 2 primeiros resultados + lógica das palavras)"
        self.detalhes.text = detalhes

class AppTabs(TabbedPanel):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.do_default_tab = False
        self.tab_pos = 'top_mid'
        self.background_color = (0.95, 0.95, 0.95, 1)
        
        # Primeira aba (principal)
        tab1 = TabbedPanelItem(text='Processador')
        tab1.add_widget(MainTab())
        self.add_widget(tab1)
        
        # Segunda aba (instruções)
        tab2 = TabbedPanelItem(text='Instruções')
        instr = ScrollView()
        texto = Label(
            text=(
                "[b]Como usar:[/b]\n\n"
                "1. Digite um número na primeira aba.\n"
                "2. Clique em 'Processar Número'.\n"
                "   • Zeros são substituídos pela soma dos dígitos anteriores.\n"
                "   • Depois soma-se os dígitos até restar um único (funilação).\n\n"
                "3. Preencha 3 palavras distintas.\n"
                "4. Clique em 'Gerar Senha Final'.\n\n"
                "[b]Regras das palavras:[/b]\n"
                "• Vogais: deslocamento -1 × tamanho da palavra no ciclo a-e-i-o-u\n"
                "• Consoantes: deslocamento +2 × tamanho (3 à frente - 1 atrás)\n\n"
                "A senha combina o número processado (com retrocesso aleatório),\n"
                "os 2 primeiros resultados transformados e a lógica das palavras."
            ),
            markup=True,
            size_hint_y=None,
            text_size=(Window.width - dp(30), None),
            valign='top',
            padding=(dp(10), dp(10))
        )
        texto.bind(texture_size=texto.setter('size'))
        instr.add_widget(texto)
        tab2.add_widget(instr)
        self.add_widget(tab2)

class SenhaApp(App):
    def build(self):
        Window.clearcolor = (0.98, 0.98, 0.98, 1)
        return AppTabs()

if __name__ == '__main__':
    SenhaApp().run()
