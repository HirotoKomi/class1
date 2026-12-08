from dataclasses import field
import math
import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK

@ft.control
class ScienceButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_800
    color: ft.Colors = ft.Colors.WHITE

DIGIT = ("0","1","2","3","4","5","6","7","8","9")
BINARY = ("+","-","*","/","x^y")
UNARY = ("sin","cos","tan","asin","acos","atan","log","√","x²","10^x","e^x")



@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 450
        # Trueならば度表示、Falseならばラジアン表示
        self.deg_mode = True 
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)
        self.expression = ft.Text(value="", color=ft.Colors.WHITE_54, size=15)
        click = self.button_clicked

        self.deg_button = ScienceButton(content="Deg", on_click=click)
        
        def science(labels):
            return [ScienceButton(content=label,on_click=click) for label in labels]    
        
        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.expression],
                    alignment=ft.MainAxisAlignment.END,
                ),
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                ft.Row(controls=[self.deg_button,*science(["π", "e", "x^y"])]),
                ft.Row(controls=science(["asin", "acos", "atan", "x²"])),
                ft.Row(controls=science(["log", "ln", "10^x", "e^x"])),
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")
        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.expression.value = ""
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            self.term = None
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data in BINARY:
            self.history += f"{self.current_text()} {data}"
            self.term = None
            self.expression.value = self.history
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = "0"
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data in ("="):
            text = self.history + self.current_text() + " ="
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()
            self.expression.value = text

        elif data in ("%"):
            text = self.current_text() + "%"
            self.result.value = self.format_number(float(self.result.value) / 100)
            self.reset()
            self.expression.value = text

        elif data in ("+/-"):
            self.term = None
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)

            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )

        elif data in ("π"):
            self.result.value = self.format_number(math.pi)
            self.term = "π"
            self.new_operand = True

        elif data in ("e"):
            self.result.value = self.format_number(math.e)
            self.term = "e"
            self.new_operand = True

        elif data in ("Deg", "Rad"):
            self.deg_mode = not self.deg_mode
            e.control.content = "Deg" if self.deg_mode else "Rad"

        elif data in UNARY:
            old = self.current_text()
            self.result.value = self.apply_function(data,float(self.result.value))
            self.term = self.term_for(data, old)
            self.new_operand = True


        self.update()

    def format_number(self, num):

        if isinstance(num, complex) or math.isnan(num) or math.isinf(num):
            return "Error"
        num = round(num, 10)
        if float(num).is_integer():
            return str(int(num))
        if float(num).is_integer():
            return str(int(num))
        return str(num)

    def to_rad(self,x):
        return math.radians(x) if self.deg_mode else x

    def from_rad(self,x):
        return math.degrees(x) if self.deg_mode else x

    def calculate(self, operand1, operand2, operator):
        try:
            if operator == "+":
                return self.format_number(operand1 + operand2)

            elif operator == "-":
                return self.format_number(operand1 - operand2)

            elif operator == "*":
                return self.format_number(operand1 * operand2)

            elif operator == "/":
                if operand2 == 0:
                    return "Error"
                else:
                    return self.format_number(operand1 / operand2)

            elif operator == "x^y":
                return self.format_number(operand1 ** operand2)
        except (ValueError, OverflowError, ZeroDivisionError):
            return "Error"

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True
        self.history = ""
        self.term = None

    def current_text(self):
        return self.term if self.term is not None else self.result.value

    def term_for(self, name, old):
        if name == "x²":
            return f"({old})²"
        if name == "10^x":
            return f"10^({old})"
        if name == "e^x":
            return f"e^({old})"
        return f"{name}({old})"
    
    def apply_function(self, name, x):
        try:
            if name == "sin":
                r = math.sin(self.to_rad(x))
            elif name == "cos":
                r = math.cos(self.to_rad(x))
            elif name == "tan":
                rad = self.to_rad(x)
                if abs(math.cos(rad)) < 1e-12:  # 90° など tan が定義されない点
                    return "Error"
                r = math.tan(rad)
            elif name == "asin":
                r = self.from_rad(math.asin(x))
            elif name == "acos":
                r = self.from_rad(math.acos(x))
            elif name == "atan":
                r = self.from_rad(math.atan(x))
            elif name == "log":  # 常用対数 log10
                r = math.log10(x)
            elif name == "ln":  # 自然対数 loge
                r = math.log(x)
            elif name == "√":
                r = math.sqrt(x)
            elif name == "x²":
                r = x * x
            elif name == "10^x":
                r = 10**x
            elif name == "e^x":
                r = math.exp(x)
            else:
                return "Error"
            return self.format_number(r)
        except (ValueError, OverflowError, ZeroDivisionError):
            return "Error"


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    # create application instance
    calc = CalculatorApp()

    # add application's root control to the page
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)