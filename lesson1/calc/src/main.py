import math
from dataclasses import field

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

# ボタンを追加
@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.DEEP_PURPLE_ACCENT_700
    color: ft.Colors = ft.Colors.WHITE
    # 左右のパディングを０に近づける
    style: ft.ButtonStyle = field(
        default_factory=lambda: ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=4))
    )

@ft.control
class CalcApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 520. #幅を広く変更
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", size=20, color=ft.Colors.WHITE)
        self.content = ft.Column(
            controls=[
                ft.Row(controls=[self.result], alignment=ft.MainAxisAlignment.END),
                ft.Row(
                    controls=[
                        ScientificButton(content="x²", on_click=self.button_clicked),
                        ScientificButton(content="e", on_click=self.button_clicked),
                        ExtraActionButton(content="AC" , on_click=self.button_clicked),
                        ExtraActionButton(content="+/-" , on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="sin", on_click=self.button_clicked),
                        ScientificButton(content="ln", on_click=self.button_clicked),
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="cos", on_click=self.button_clicked),
                        ScientificButton(content="log₁₀", on_click=self.button_clicked),
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="tan", on_click=self.button_clicked),
                        ScientificButton(content="π", on_click=self.button_clicked),
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="²√x", on_click=self.button_clicked),
                        ScientificButton(content="³√x", on_click=self.button_clicked),
                        DigitButton(content="0", expand=2, on_click=self.button_clicked),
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
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data in ("+", "-", "*", "/"):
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
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data in ("%"):
            self.result.value = float(self.result.value) / 100
            self.reset()

        elif data in ("+/-"):
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)

            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )
        #　円周率"π"とネイピア数"e"の計算機能の追加
        elif data in ("π", "e"):
          val = math.pi if data == "π" else math.e
          self.result.value = str(val)
          self.new_operand = True

        # 三角関数の計算機能の追加
        elif data in ("sin", "cos", "tan"):
          val = float(self.result.value)
          if data == "sin":
              res = math.sin(val)
          elif data == "cos":
              res = math.cos(val)
          elif data == "tan":
              res = math.tan(val)
          self.result.value = str(self.format_number(round(res, 10)))
          self.new_operand = True

        # 2乗・2乗根・3乗根の計算機能を追加
        elif data in ("x²", "²√x", "³√x"):
          val = float(self.result.value)
          if data == "x²":
              res = val**2
              self.result.value = str(self.format_number(round(res, 10)))
              self.new_operand = True
          elif data == "²√x":
              if val < 0:
                  self.result.value = "Error"
                  self.reset()
              else:
                  res = math.sqrt(val)
                  self.result.value = str(self.format_number(round(res, 10)))
                  self.new_operand = True
          elif data == "³√x":
              res = (
                  math.cbrt(val)
                  if hasattr(math, "cbrt")
                  else (-((-val) ** (1 / 3)) if val < 0 else val ** (1 / 3))
              )
              self.result.value = str(self.format_number(round(res, 10)))
              self.new_operand = True

        # 対数の計算機能を追加
        elif data in ("ln", "log₁₀"):
          val = float(self.result.value)
          if val <= 0:
              self.result.value = "Error"
              self.reset()
          else:
              res = math.log(val) if data == "ln" else math.log10(val)
              self.result.value = str(self.format_number(round(res, 10)))
              self.new_operand = True

        self.update()
            
    def format_number(self,num):

        if num % 1 == 0:
            return str(int(num))
        else:
            return num

    def calculate(self, operand1, operand2, operator):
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
        
    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"

    calc = CalcApp()

    page.add(calc)


if __name__ == "__main__":
    ft.run(main)
