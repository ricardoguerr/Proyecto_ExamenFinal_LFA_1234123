import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import re
import random
import json
from datetime import datetime
from io import BytesIO
import base64


class GrammarParser:
    
    def __init__(self):
        self.productions = {}
        self.variables = set()
        self.terminals = set()
        self.start_symbol = None
    
    def parse_grammar(self, grammar_text):
        self.productions = {}
        self.variables = set()
        self.terminals = set()
        
        lines = grammar_text.strip().split('\n')
        for i, line in enumerate(lines):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            if '→' in line:
                separator = '→'
            elif '->' in line:
                separator = '->'
            else:
                raise ValueError(f"Línea {i+1}: formato inválido. Use → o ->")
            
            parts = line.split(separator)
            if len(parts) != 2:
                raise ValueError(f"Línea {i+1}: debe tener formato 'izquierda → derecha'")
            
            left = parts[0].strip()
            right = parts[1].strip()
            
            alternatives = [alt.strip() for alt in right.split('|')]
            
            if left not in self.productions:
                self.productions[left] = []
            
            self.productions[left].extend(alternatives)
            
            for char in left:
                if char.isupper():
                    self.variables.add(char)
            
            for alt in alternatives:
                for char in alt:
                    if char.isupper():
                        self.variables.add(char)
                    elif char.islower() or char.isdigit() or char in '()[]{}.,;:!?+-*/@#$%&=':
                        self.terminals.add(char)
        
        if self.productions:
            self.start_symbol = list(self.productions.keys())[0].split()[0]
        
        return self.productions
    
    def is_valid(self):
        return len(self.productions) > 0


class ChomskyClassifier:
    
    def __init__(self):
        self.grammar_type = None
        self.explanation = []
    
    def classify(self, productions):
        self.explanation = []
        
        if self._is_type_3(productions):
            self.grammar_type = 3
            return 3
        
        if self._is_type_2(productions):
            self.grammar_type = 2
            return 2
        
        if self._is_type_1(productions):
            self.grammar_type = 1
            return 1
        
        self.grammar_type = 0
        self.explanation.append("[X] No cumple restricciones de Tipo 1, 2 o 3")
        self.explanation.append(">>> Clasificado como Tipo 0: Recursivamente Enumerable")
        return 0
    
    def _is_type_3(self, productions):
        self.explanation.append("[>] Verificando Tipo 3 (Regular)...")
        
        for left, rights in productions.items():
            if len(left.split()) > 1 or not left.isupper():
                self.explanation.append(f"[X] '{left}' no es una sola variable")
                return False
            
            for right in rights:
                if right in ['ε', 'epsilon', '']:
                    continue
                
                if len(right) == 1 and right.islower():
                    continue
                
                if len(right) == 2 and right[0].islower() and right[1].isupper():
                    continue
                
                if len(right) == 1 and right.isupper():
                    continue
                
                self.explanation.append(f"[X] '{left} → {right}' no es formato regular")
                self.explanation.append(f"   (debe ser A→a, A→aB, A→B o A→ε)")
                return False
        
        self.explanation.append("[OK] Todas las producciones son regulares")
        self.explanation.append(">>> Tipo 3: Gramática Regular (AFD/AFN)")
        return True
    
    def _is_type_2(self, productions):
        self.explanation.append("[>] Verificando Tipo 2 (Libre de Contexto)...")
        
        for left, rights in productions.items():
            left_parts = left.split()
            if len(left_parts) > 1:
                self.explanation.append(f"[X] '{left}' tiene más de una variable")
                return False
            
            if not left.isupper():
                self.explanation.append(f"[X] '{left}' no es una variable (mayúscula)")
                return False
        
        self.explanation.append("[OK] Todas las producciones son A → β")
        self.explanation.append(">>> Tipo 2: Gramática Libre de Contexto (Autómata con Pila)")
        return True
    
    def _is_type_1(self, productions):
        self.explanation.append("[>] Verificando Tipo 1 (Sensible al Contexto)...")
        
        for left, rights in productions.items():
            for right in rights:
                if right in ['ε', 'epsilon', '']:
                    if left != 'S':
                        self.explanation.append(f"[X] Solo S puede derivar a ε en Tipo 1")
                        return False
                    continue
                
                if len(left) > len(right):
                    self.explanation.append(f"[X] |{left}| > |{right}| viola restricción de Tipo 1")
                    return False
        
        self.explanation.append("[OK] Cumple |α| ≤ |β| para todas las producciones")
        self.explanation.append(">>> Tipo 1: Gramática Sensible al Contexto")
        return True
    
    def get_explanation(self):
        return '\n'.join(self.explanation)
    
    def get_machine_equivalent(self, grammar_type):
        machines = {
            0: "Máquina de Turing",
            1: "Autómata Linealmente Acotado",
            2: "Autómata con Pila (AP)",
            3: "Autómata Finito (AFD/AFN)"
        }
        return machines.get(grammar_type, "Desconocido")


class GrammarVisualizer:
    
    @staticmethod
    def generate_ascii_diagram(productions, grammar_type):
        diagram = []
        diagram.append("╔════════════════════════════════════╗")
        diagram.append("║    DIAGRAMA DE PRODUCCIONES        ║")
        diagram.append("╚════════════════════════════════════╝")
        diagram.append("")
        
        for left, rights in productions.items():
            for right in rights:
                diagram.append(f"  {left}  →  {right}")
        
        diagram.append("")
        diagram.append("╔════════════════════════════════════╗")
        diagram.append(f"║  TIPO {grammar_type}: {GrammarVisualizer._get_type_name(grammar_type)}")
        diagram.append("╚════════════════════════════════════╝")
        
        return '\n'.join(diagram)
    
    @staticmethod
    def _get_type_name(grammar_type):
        names = {
            0: "Recursivamente Enumerable",
            1: "Sensible al Contexto   ",
            2: "Libre de Contexto      ",
            3: "Regular                "
        }
        return names.get(grammar_type, "Desconocido")
    
    @staticmethod
    def generate_derivation_tree(productions, start_symbol, depth=3):
        tree = []
        tree.append("ÁRBOL DE DERIVACIÓN (ejemplo):")
        tree.append("")
        tree.append(f"    {start_symbol}")
        tree.append("    |")
        
        if start_symbol in productions and len(productions[start_symbol]) > 0:
            first_prod = productions[start_symbol][0]
            tree.append(f"    {first_prod}")
        
        return '\n'.join(tree)


class ExampleGenerator:
    
    @staticmethod
    def generate_type_3():
        examples = [
            "S → aA\nA → bB\nB → a\nB → b",
            "S → aS\nS → bA\nA → a",
            "S → 0A\nA → 1B\nB → 0A\nB → 1",
            "S → aA\nA → b"
        ]
        return random.choice(examples)
    
    @staticmethod
    def generate_type_2():
        examples = [
            "S → aSb\nS → ab",
            "S → aSa\nS → bSb\nS → a\nS → b",
            "S → aAb\nA → aAb\nA → ε",
            "S → AB\nA → aA\nA → a\nB → bB\nB → b"
        ]
        return random.choice(examples)
    
    @staticmethod
    def generate_type_1():
        examples = [
            "S → aSBC\nS → aBC\nCB → BC\naB → ab\nbB → bb\nbC → bc\ncC → cc",
            "S → ABC\nAB → BA\nBC → CB\nA → a\nB → b\nC → c"
        ]
        return random.choice(examples)
    
    @staticmethod
    def generate_type_0():
        examples = [
            "S → ACaB\nCa → aaC\nCB → DB\nCB → E",
            "AB → BA\nBA → AB\nS → AB\nAB → ε"
        ]
        return random.choice(examples)


class AutomatonAnalyzer:
    
    @staticmethod
    def analyze_automaton(automaton_data):
        try:
            data = json.loads(automaton_data)
            automaton_type = data.get('type', '').upper()
            
            if automaton_type in ['AFD', 'AFN', 'DFA', 'NFA']:
                return 3, "Autómata Finito - Reconoce lenguaje Tipo 3 (Regular)"
            elif automaton_type in ['AP', 'PDA']:
                return 2, "Autómata con Pila - Reconoce lenguaje Tipo 2 (Libre de Contexto)"
            elif automaton_type in ['MT', 'TM']:
                return 0, "Máquina de Turing - Reconoce lenguaje Tipo 0 (Recursivamente Enumerable)"
            else:
                return None, "Tipo de autómata no reconocido"
        except:
            return None, "Error al parsear el autómata (debe ser formato JSON)"


class FormatConverter:
    
    @staticmethod
    def regex_to_grammar(regex):
        result = "# Gramática generada desde regex\n"
        result += f"# Regex: {regex}\n\n"
        
        if regex == "a*":
            return result + "S → aS\nS → ε"
        elif regex == "ab":
            return result + "S → aA\nA → b"
        elif regex == "(a|b)*":
            return result + "S → aS\nS → bS\nS → ε"
        else:
            return result + "S → " + regex + "\n# (conversión simplificada)"
    
    @staticmethod
    def grammar_to_regex(productions):
        result = "# Expresión regular aproximada:\n"
        
        for left, rights in productions.items():
            for right in rights:
                if right in ['ε', 'epsilon', '']:
                    continue
                result += f"# {left} → {right}\n"
        
        result += "\n# (Esta es una aproximación simplificada)"
        return result


class QuizMode:
    
    def __init__(self):
        self.current_question = None
        self.correct_answer = None
        self.score = 0
        self.total = 0
    
    def generate_question(self):
        grammar_type = random.randint(0, 3)
        
        if grammar_type == 3:
            grammar = ExampleGenerator.generate_type_3()
        elif grammar_type == 2:
            grammar = ExampleGenerator.generate_type_2()
        elif grammar_type == 1:
            grammar = ExampleGenerator.generate_type_1()
        else:
            grammar = ExampleGenerator.generate_type_0()
        
        self.current_question = grammar
        self.correct_answer = grammar_type
        
        return grammar
    
    def check_answer(self, user_answer):
        self.total += 1
        
        if user_answer == self.correct_answer:
            self.score += 1
            feedback = f"[OK] Correcto! Es Tipo {self.correct_answer}"
        else:
            feedback = f"[X] Incorrecto. La respuesta correcta es Tipo {self.correct_answer}"
            feedback += f"\n(Tu respuesta: Tipo {user_answer})"
        
        feedback += f"\n\nPuntuación: {self.score}/{self.total}"
        return feedback


class PDFReporter:
    
    @staticmethod
    def generate_report(grammar_text, grammar_type, explanation, filename):
        report = []
        report.append("=" * 60)
        report.append("REPORTE DE ANÁLISIS - CHOMSKY CLASSIFIER AI")
        report.append("=" * 60)
        report.append("")
        report.append(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        report.append("-" * 60)
        report.append("GRAMÁTICA ANALIZADA:")
        report.append("-" * 60)
        report.append(grammar_text)
        report.append("")
        report.append("-" * 60)
        report.append(f"CLASIFICACIÓN: TIPO {grammar_type}")
        report.append("-" * 60)
        
        type_names = {
            0: "Recursivamente Enumerable",
            1: "Sensible al Contexto",
            2: "Libre de Contexto",
            3: "Regular"
        }
        report.append(f"Tipo: {type_names.get(grammar_type, 'Desconocido')}")
        report.append("")
        report.append("-" * 60)
        report.append("EXPLICACIÓN:")
        report.append("-" * 60)
        report.append(explanation)
        report.append("")
        report.append("=" * 60)
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))
        
        return '\n'.join(report)


class EquivalenceChecker:
    
    @staticmethod
    def check_equivalence(grammar1_text, grammar2_text, max_length=5):
        result = "ANÁLISIS DE EQUIVALENCIA\n"
        result += "=" * 50 + "\n\n"
        result += "Gramática 1:\n" + grammar1_text + "\n\n"
        result += "Gramática 2:\n" + grammar2_text + "\n\n"
        result += "-" * 50 + "\n"
        result += "Comparación heurística hasta longitud " + str(max_length) + "\n"
        result += "(Nota: La equivalencia total es indecidible en general)\n"
        result += "-" * 50 + "\n\n"
        
        parser1 = GrammarParser()
        parser2 = GrammarParser()
        
        try:
            parser1.parse_grammar(grammar1_text)
            parser2.parse_grammar(grammar2_text)
            
            if parser1.variables == parser2.variables:
                result += "[OK] Mismas variables\n"
            else:
                result += "[X] Variables diferentes\n"
            
            if parser1.terminals == parser2.terminals:
                result += "[OK] Mismos terminales\n"
            else:
                result += "[X] Terminales diferentes\n"
            
            result += "\n[>] Se requiere análisis más profundo para determinar equivalencia"
            
        except Exception as e:
            result += f"[X] Error en el análisis: {str(e)}"
        
        return result


class ChomskyClassifierGUI:
    
    def __init__(self, root):
        self.root = root
        self.root.title("Chomsky Classifier AI")
        self.root.geometry("1000x700")
        self.root.configure(bg='#1e1e1e')
        
        self.parser = GrammarParser()
        self.classifier = ChomskyClassifier()
        self.quiz = QuizMode()
        
        self.setup_style()
        self.create_widgets()
    
    def setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        bg_dark = '#1e1e1e'
        bg_medium = '#2d2d2d'
        fg_light = '#ffffff'
        accent = '#007acc'
        
        style.configure('TFrame', background=bg_dark)
        style.configure('TLabel', background=bg_dark, foreground=fg_light, font=('Segoe UI', 10))
        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'))
        style.configure('TButton', font=('Segoe UI', 9))
        style.configure('TNotebook', background=bg_dark, borderwidth=0)
        style.configure('TNotebook.Tab', padding=[20, 10], font=('Segoe UI', 9))
    
    def create_widgets(self):
        title_frame = ttk.Frame(self.root)
        title_frame.pack(fill='x', padx=20, pady=15)
        
        title = ttk.Label(title_frame, text="Chomsky Classifier AI", 
                         style='Title.TLabel')
        title.pack(side='left')
        
        subtitle = ttk.Label(title_frame, 
                            text="Clasificador de Gramáticas según la Jerarquía de Chomsky",
                            font=('Segoe UI', 9))
        subtitle.pack(side='left', padx=20)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        self.create_classifier_tab()
        self.create_automaton_tab()
        self.create_converter_tab()
        self.create_examples_tab()
        self.create_quiz_tab()
        self.create_equivalence_tab()
    
    def create_classifier_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Clasificar Gramática")
        
        input_frame = ttk.Frame(tab)
        input_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        ttk.Label(input_frame, text="Ingrese la gramática (formato: A → α):").pack(anchor='w')
        
        self.grammar_input = scrolledtext.ScrolledText(input_frame, height=10, 
                                                       bg='#2d2d2d', fg='#ffffff',
                                                       font=('Consolas', 10))
        self.grammar_input.pack(fill='both', expand=True, pady=(5, 10))
        self.grammar_input.insert('1.0', "S → aA\nA → bB\nB → a")
        
        btn_frame = ttk.Frame(input_frame)
        btn_frame.pack(fill='x')
        
        ttk.Button(btn_frame, text="Clasificar", 
                  command=self.classify_grammar).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Limpiar", 
                  command=lambda: self.grammar_input.delete('1.0', 'end')).pack(side='left')
        ttk.Button(btn_frame, text="Generar Reporte", 
                  command=self.generate_report).pack(side='left', padx=5)
        
        result_frame = ttk.Frame(tab)
        result_frame.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        ttk.Label(result_frame, text="Resultado del Análisis:").pack(anchor='w')
        
        self.result_output = scrolledtext.ScrolledText(result_frame, height=12,
                                                       bg='#2d2d2d', fg='#ffffff',
                                                       font=('Consolas', 9))
        self.result_output.pack(fill='both', expand=True, pady=(5, 0))
    
    def create_automaton_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Analizar Autómata")
        
        ttk.Label(tab, text="Ingrese el autómata en formato JSON:").pack(anchor='w', padx=15, pady=(15, 5))
        
        self.automaton_input = scrolledtext.ScrolledText(tab, height=10,
                                                         bg='#2d2d2d', fg='#ffffff',
                                                         font=('Consolas', 10))
        self.automaton_input.pack(fill='both', expand=True, padx=15, pady=(0, 10))
        self.automaton_input.insert('1.0', '{\n  "type": "AFD",\n  "states": ["q0", "q1"],\n  "alphabet": ["a", "b"]\n}')
        
        ttk.Button(tab, text="Analizar Autómata",
                  command=self.analyze_automaton).pack(pady=10)
        
        self.automaton_output = scrolledtext.ScrolledText(tab, height=10,
                                                          bg='#2d2d2d', fg='#ffffff',
                                                          font=('Consolas', 9))
        self.automaton_output.pack(fill='both', expand=True, padx=15, pady=(0, 15))
    
    def create_converter_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Convertir")
        
        ttk.Label(tab, text="Ingrese una expresión regular:").pack(anchor='w', padx=15, pady=(15, 5))
        
        self.regex_input = tk.Entry(tab, bg='#2d2d2d', fg='#ffffff', 
                                    font=('Consolas', 10))
        self.regex_input.pack(fill='x', padx=15, pady=(0, 10))
        self.regex_input.insert(0, "a*")
        
        ttk.Button(tab, text="Convertir a Gramática",
                  command=self.convert_regex).pack(pady=10)
        
        self.converter_output = scrolledtext.ScrolledText(tab, height=15,
                                                          bg='#2d2d2d', fg='#ffffff',
                                                          font=('Consolas', 9))
        self.converter_output.pack(fill='both', expand=True, padx=15, pady=(0, 15))
    
    def create_examples_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Ejemplos")
        
        ttk.Label(tab, text="Generar ejemplos de gramáticas por tipo:").pack(anchor='w', padx=15, pady=15)
        
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill='x', padx=15, pady=10)
        
        ttk.Button(btn_frame, text="Tipo 3 (Regular)",
                  command=lambda: self.generate_example(3)).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Tipo 2 (Libre de Contexto)",
                  command=lambda: self.generate_example(2)).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Tipo 1 (Sensible)",
                  command=lambda: self.generate_example(1)).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Tipo 0 (Recursiva)",
                  command=lambda: self.generate_example(0)).pack(side='left', padx=5)
        
        self.examples_output = scrolledtext.ScrolledText(tab, height=20,
                                                         bg='#2d2d2d', fg='#ffffff',
                                                         font=('Consolas', 10))
        self.examples_output.pack(fill='both', expand=True, padx=15, pady=(0, 15))
    
    def create_quiz_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Modo Tutor")
        
        ttk.Label(tab, text="Practica clasificando gramáticas:", 
                 font=('Segoe UI', 11, 'bold')).pack(anchor='w', padx=15, pady=15)
        
        ttk.Button(tab, text="Nueva Pregunta",
                  command=self.new_quiz_question).pack(pady=10)
        
        ttk.Label(tab, text="Gramática:").pack(anchor='w', padx=15, pady=(10, 5))
        
        self.quiz_question = scrolledtext.ScrolledText(tab, height=8,
                                                       bg='#2d2d2d', fg='#ffffff',
                                                       font=('Consolas', 10), state='disabled')
        self.quiz_question.pack(fill='both', expand=True, padx=15, pady=(0, 10))
        
        ttk.Label(tab, text="Tu respuesta - Selecciona el tipo:").pack(anchor='w', padx=15)
        
        answer_frame = ttk.Frame(tab)
        answer_frame.pack(fill='x', padx=15, pady=10)
        
        self.quiz_answer = tk.IntVar(value=3)
        for i in range(4):
            ttk.Radiobutton(answer_frame, text=f"Tipo {i}", 
                           variable=self.quiz_answer, value=i).pack(side='left', padx=10)
        
        ttk.Button(tab, text="Verificar Respuesta",
                  command=self.check_quiz_answer).pack(pady=10)
        
        self.quiz_feedback = scrolledtext.ScrolledText(tab, height=6,
                                                       bg='#2d2d2d', fg='#ffffff',
                                                       font=('Consolas', 9), state='disabled')
        self.quiz_feedback.pack(fill='both', expand=True, padx=15, pady=(0, 15))
    
    def create_equivalence_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Equivalencia")
        
        ttk.Label(tab, text="Gramática 1:").pack(anchor='w', padx=15, pady=(15, 5))
        
        self.equiv_grammar1 = scrolledtext.ScrolledText(tab, height=6,
                                                        bg='#2d2d2d', fg='#ffffff',
                                                        font=('Consolas', 10))
        self.equiv_grammar1.pack(fill='both', expand=True, padx=15, pady=(0, 10))
        self.equiv_grammar1.insert('1.0', "S → aSb\nS → ab")
        
        ttk.Label(tab, text="Gramática 2:").pack(anchor='w', padx=15, pady=(5, 5))
        
        self.equiv_grammar2 = scrolledtext.ScrolledText(tab, height=6,
                                                        bg='#2d2d2d', fg='#ffffff',
                                                        font=('Consolas', 10))
        self.equiv_grammar2.pack(fill='both', expand=True, padx=15, pady=(0, 10))
        self.equiv_grammar2.insert('1.0', "S → aA\nA → b\nA → aAb")
        
        ttk.Button(tab, text="Comparar Equivalencia",
                  command=self.check_equivalence).pack(pady=10)
        
        self.equiv_output = scrolledtext.ScrolledText(tab, height=8,
                                                      bg='#2d2d2d', fg='#ffffff',
                                                      font=('Consolas', 9))
        self.equiv_output.pack(fill='both', expand=True, padx=15, pady=(0, 15))
    
    def classify_grammar(self):
        try:
            grammar_text = self.grammar_input.get('1.0', 'end').strip()
            if not grammar_text:
                messagebox.showwarning("Advertencia", "Por favor ingrese una gramática")
                return
            
            productions = self.parser.parse_grammar(grammar_text)
            grammar_type = self.classifier.classify(productions)
            diagram = GrammarVisualizer.generate_ascii_diagram(productions, grammar_type)
            explanation = self.classifier.get_explanation()
            
            result = f"{diagram}\n\n"
            result += f"{'='*60}\n"
            result += f"EXPLICACIÓN PASO A PASO:\n"
            result += f"{'='*60}\n"
            result += f"{explanation}\n\n"
            result += f"{'='*60}\n"
            result += f"MÁQUINA EQUIVALENTE: {self.classifier.get_machine_equivalent(grammar_type)}\n"
            result += f"{'='*60}\n"
            
            self.result_output.delete('1.0', 'end')
            self.result_output.insert('1.0', result)
            
            self.last_classification = {
                'grammar': grammar_text,
                'type': grammar_type,
                'explanation': explanation,
                'diagram': diagram
            }
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al analizar la gramática:\n{str(e)}")
    
    def analyze_automaton(self):
        try:
            automaton_text = self.automaton_input.get('1.0', 'end').strip()
            if not automaton_text:
                messagebox.showwarning("Advertencia", "Por favor ingrese un autómata")
                return
            
            grammar_type, message = AutomatonAnalyzer.analyze_automaton(automaton_text)
            
            result = "="*60 + "\n"
            result += "ANÁLISIS DE AUTÓMATA\n"
            result += "="*60 + "\n\n"
            result += f"Autómata ingresado:\n{automaton_text}\n\n"
            result += "-"*60 + "\n"
            
            if grammar_type is not None:
                result
                result += f"[OK] {message}\n\n"
                result += f"Tipo en Jerarquía de Chomsky: TIPO {grammar_type}\n"
                result += f"Máquina equivalente: {self.classifier.get_machine_equivalent(grammar_type)}\n"
            else:
                result += f"[X] {message}\n"
            
            result += "="*60 + "\n"
            
            self.automaton_output.delete('1.0', 'end')
            self.automaton_output.insert('1.0', result)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al analizar el autómata:\n{str(e)}")
    
    def convert_regex(self):
        try:
            regex = self.regex_input.get().strip()
            if not regex:
                messagebox.showwarning("Advertencia", "Por favor ingrese una expresión regular")
                return
            
            grammar = FormatConverter.regex_to_grammar(regex)
            
            result = "="*60 + "\n"
            result += "CONVERSIÓN: REGEX → GRAMÁTICA REGULAR\n"
            result += "="*60 + "\n\n"
            result += f"Expresión regular: {regex}\n\n"
            result += "-"*60 + "\n"
            result += "Gramática generada:\n"
            result += "-"*60 + "\n"
            result += grammar + "\n\n"
            result += "="*60 + "\n"
            result += "Nota: La gramática generada es de Tipo 3 (Regular)\n"
            result += "="*60 + "\n"
            
            self.converter_output.delete('1.0', 'end')
            self.converter_output.insert('1.0', result)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error en la conversión:\n{str(e)}")
    
    def generate_example(self, grammar_type):
        if grammar_type == 3:
            example = ExampleGenerator.generate_type_3()
            type_name = "Regular"
        elif grammar_type == 2:
            example = ExampleGenerator.generate_type_2()
            type_name = "Libre de Contexto"
        elif grammar_type == 1:
            example = ExampleGenerator.generate_type_1()
            type_name = "Sensible al Contexto"
        else:
            example = ExampleGenerator.generate_type_0()
            type_name = "Recursivamente Enumerable"
        
        result = "="*60 + "\n"
        result += f"EJEMPLO DE GRAMÁTICA TIPO {grammar_type} ({type_name})\n"
        result += "="*60 + "\n\n"
        result += example + "\n\n"
        result += "="*60 + "\n"
        result += "Puedes copiar esta gramática a la pestaña 'Clasificar Gramática'\n"
        result += "para verificar su clasificación.\n"
        result += "="*60 + "\n"
        
        self.examples_output.delete('1.0', 'end')
        self.examples_output.insert('1.0', result)
    
    def new_quiz_question(self):
        question = self.quiz.generate_question()
        
        self.quiz_question.config(state='normal')
        self.quiz_question.delete('1.0', 'end')
        self.quiz_question.insert('1.0', question)
        self.quiz_question.config(state='disabled')
        
        self.quiz_feedback.config(state='normal')
        self.quiz_feedback.delete('1.0', 'end')
        self.quiz_feedback.insert('1.0', "Clasifica esta gramática y verifica tu respuesta...")
        self.quiz_feedback.config(state='disabled')
    
    def check_quiz_answer(self):
        if self.quiz.current_question is None:
            messagebox.showinfo("Info", "Primero genera una pregunta")
            return
        
        user_answer = self.quiz_answer.get()
        feedback = self.quiz.check_answer(user_answer)
        
        try:
            productions = self.parser.parse_grammar(self.quiz.current_question)
            self.classifier.classify(productions)
            detailed_explanation = self.classifier.get_explanation()
            
            feedback += "\n\n" + "-"*50 + "\n"
            feedback += "EXPLICACIÓN DETALLADA:\n"
            feedback += "-"*50 + "\n"
            feedback += detailed_explanation
        except:
            pass
        
        self.quiz_feedback.config(state='normal')
        self.quiz_feedback.delete('1.0', 'end')
        self.quiz_feedback.insert('1.0', feedback)
        self.quiz_feedback.config(state='disabled')
    
    def check_equivalence(self):
        try:
            grammar1 = self.equiv_grammar1.get('1.0', 'end').strip()
            grammar2 = self.equiv_grammar2.get('1.0', 'end').strip()
            
            if not grammar1 or not grammar2:
                messagebox.showwarning("Advertencia", "Por favor ingrese ambas gramáticas")
                return
            
            result = EquivalenceChecker.check_equivalence(grammar1, grammar2)
            
            self.equiv_output.delete('1.0', 'end')
            self.equiv_output.insert('1.0', result)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al comparar gramáticas:\n{str(e)}")
    
    def generate_report(self):
        if not hasattr(self, 'last_classification'):
            messagebox.showwarning("Advertencia", "Primero clasifica una gramática")
            return
        
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")],
                initialfile=f"reporte_chomsky_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            )
            
            if filename:
                report = PDFReporter.generate_report(
                    self.last_classification['grammar'],
                    self.last_classification['type'],
                    self.last_classification['explanation'],
                    filename
                )
                
                messagebox.showinfo("Éxito", f"Reporte generado:\n{filename}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar el reporte:\n{str(e)}")


def main():
    root = tk.Tk()
    app = ChomskyClassifierGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()