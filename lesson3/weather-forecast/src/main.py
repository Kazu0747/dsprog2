import flet as ft
import requests

# 気象庁APIのエンドポイント
AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"

# 気象庁のforecast APIで直接取得可能な都道府県・地方コード一覧
VALID_FORECAST_CODES = {
    "011000", "012000", "013000", "014100", "015000", "016000", "017000",  # 北海道
    "020000", "030000", "040000", "050000", "060000", "070000",            # 東北
    "080000", "090000", "100000", "110000", "120000", "130000", "140000",  # 関東
    "190000", "200000",                                                    # 甲信
    "150000", "160000", "170000", "180000",                                # 北陸
    "210000", "220000", "230000", "240000",                                # 東海
    "250000", "260000", "270000", "280000", "290000", "300000",            # 近畿
    "310000", "320000", "330000", "340000", "350000",                      # 中国
    "360000", "370000", "380000", "390000",                                # 四国
    "400000", "410000", "420000", "430000", "440000", "450000", "460100",  # 九州
    "471000", "472000", "473000", "474000",                                # 沖縄
}


def code_to_weather_text(code: str) -> str:
    """気象庁の3桁天気コードを日本語の天気概況に変換する"""
    if not code:
        return "晴れ"
    code_map = {
        "100": "晴れ", "101": "晴時々曇", "102": "晴一時雨", "103": "晴時々雨", "104": "晴一時雪",
        "110": "晴のち曇", "111": "晴のち曇", "112": "晴のち雨", "114": "晴のち雨", "115": "晴のち雪",
        "200": "曇り", "201": "曇時々晴", "202": "曇一時雨", "203": "曇時々雨", "204": "曇一時雪",
        "210": "曇のち晴", "211": "曇のち晴", "212": "曇のち雨", "214": "曇のち雨", "215": "曇のち雪",
        "300": "雨", "301": "雨時々晴", "302": "雨時々止む", "303": "雨時々雪",
        "311": "雨のち晴", "313": "雨のち曇", "314": "雨のち雪",
        "400": "雪", "401": "雪時々晴", "402": "雪時々止む", "403": "雪時々雨",
        "411": "雪のち晴", "413": "雪のち曇", "414": "雪のち雨",
    }
    if code in code_map:
        return code_map[code]

    first = code[0]
    if first == "1":
        return "晴時々曇" if "2" in code[1:] else ("晴一時雨" if "3" in code[1:] else "晴れ")
    elif first == "2":
        return "曇時々晴" if "1" in code[1:] else ("曇一時雨" if "3" in code[1:] else "曇り")
    elif first == "3":
        return "雨"
    elif first == "4":
        return "雪"
    return "晴れ"


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.window.width = 1050
    page.window.height = 680

    # 上部ヘッダー（晴れマークなし）
    page.appbar = ft.AppBar(
        title=ft.Text("天気予報", color="#FFFFFF", size=20, weight=ft.FontWeight.W_500),
        center_title=False,
        bgcolor="#311B92",
        actions=[
            ft.IconButton(
                icon=ft.Icons.MORE_HORIZ,
                icon_color="#FFFFFF",
                tooltip="メニュー",
            )
        ],
    )

    # 天気カードを並べるResponsiveRow
    forecast_row = ft.ResponsiveRow(
        controls=[],
        spacing=16,
        run_spacing=16,
    )

    # 選択中の地域名表示（ダークグリーン）
    selected_area_label = ft.Text(
        "地域を選択してください",
        size=15,
        weight=ft.FontWeight.BOLD,
        color="#1B3B2B",
    )

    # 右側メインエリア（淡いセージグリーン背景）
    main_area = ft.Container(
        expand=True,
        bgcolor="#DCE8E0",
        padding=20,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            spacing=16,
            controls=[
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.Icon(ft.Icons.ARROW_CIRCLE_LEFT, color="#3B6E54", size=22),
                        selected_area_label,
                    ],
                ),
                forecast_row,
            ],
        ),
    )

    # 左側サイドバーのリストビュー
    sidebar_list = ft.ListView(
        expand=True,
        spacing=0,
        padding=0,
    )

    def create_weather_card(date_str: str, weather_text: str, temp_min: str, temp_max: str) -> ft.Container:
        """1日分の天気予報カードを作成する（この段階ではアイコン未実装・テキスト情報のみ）"""
        return ft.Container(
            col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
            bgcolor="#FFFFFF",
            border_radius=12,
            padding=16,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=4,
                color="#42000000",
                offset=ft.Offset(0, 2),
            ),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
                controls=[
                    ft.Text(date_str, size=13, weight=ft.FontWeight.BOLD, color="#1B3B2B"),
                    ft.Text(
                        weather_text,
                        size=13,
                        weight=ft.FontWeight.W_600,
                        color="#2E5A44",
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=10,
                        controls=[
                            ft.Text(f"{temp_min}℃", size=12, color="#1E88E5", weight=ft.FontWeight.BOLD),
                            ft.Text("/", size=12, color="#9E9E9E"),
                            ft.Text(f"{temp_max}℃", size=12, color="#E53935", weight=ft.FontWeight.BOLD),
                        ],
                    ),
                ],
            ),
        )

    def fetch_forecast(area_code: str, area_name: str):
        """選択された地域の天気予報JSONを取得して表示を更新する"""
        selected_area_label.value = f"{area_name}（{area_code}）"
        forecast_row.controls = [
            ft.Container(
                content=ft.ProgressRing(color="#2E5A44"),
                alignment=ft.Alignment.CENTER,
                padding=40,
            )
        ]
        page.update()

        try:
            url = FORECAST_URL_TEMPLATE.format(code=area_code)
            data_json = requests.get(url, timeout=10).json()

            short_weathers_by_date = {}
            short_ts = data_json[0]["timeSeries"][0]
            for dt_str, w_text in zip(short_ts["timeDefines"], short_ts["areas"][0]["weathers"]):
                short_weathers_by_date[dt_str[:10]] = w_text.replace(" ", " ")

            cards = []
            if len(data_json) > 1:
                weekly_weather_ts = data_json[1]["timeSeries"][0]
                weekly_temp_ts = data_json[1]["timeSeries"][1]

                dates = weekly_weather_ts["timeDefines"]
                weather_codes = weekly_weather_ts["areas"][0]["weatherCodes"]
                temps_min = weekly_temp_ts["areas"][0].get("tempsMin", [])
                temps_max = weekly_temp_ts["areas"][0].get("tempsMax", [])

                for i, dt_str in enumerate(dates):
                    date_only = dt_str[:10]
                    w_code = weather_codes[i]
                    weather_text = short_weathers_by_date.get(date_only) or code_to_weather_text(w_code)
                    t_min = temps_min[i] if i < len(temps_min) else ""
                    t_max = temps_max[i] if i < len(temps_max) else ""
                    cards.append(create_weather_card(date_only, weather_text, t_min, t_max))
            else:
                for dt_str, w_text in zip(short_ts["timeDefines"], short_ts["areas"][0]["weathers"]):
                    cards.append(create_weather_card(dt_str[:10], w_text.replace(" ", " "), "", ""))

            forecast_row.controls = cards

        except Exception as e:
            forecast_row.controls = [
                ft.Container(
                    bgcolor="#FFFFFF",
                    padding=16,
                    border_radius=8,
                    content=ft.Text(f"天気予報データの取得に失敗しました: {e}", color="#D32F2F"),
                )
            ]
        page.update()

    def load_regions():
        """気象庁APIから地域リストJSONを取得してサイドバーに表示する"""
        try:
            area_json = requests.get(AREA_URL, timeout=10).json()
            centers = area_json.get("centers", {})
            offices = area_json.get("offices", {})

            sidebar_list.controls.append(
                ft.Container(
                    padding=14,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text("地域を選択", color="#C8E6C9", size=12),
                            ft.Icon(ft.Icons.ARROW_DROP_DOWN, color="#C8E6C9", size=18),
                        ],
                    ),
                )
            )

            for center_code, center_info in centers.items():
                center_name = center_info["name"]
                child_codes = center_info.get("children", [])

                prefecture_tiles = []
                for office_code in child_codes:
                    if office_code in offices and office_code in VALID_FORECAST_CODES:
                        office_name = offices[office_code]["name"]
                        prefecture_tiles.append(
                            ft.ListTile(
                                title=ft.Text(office_name, color="#FFFFFF", size=13),
                                subtitle=ft.Text(office_code, color="#A5D6A7", size=11),
                                dense=True,
                                on_click=lambda e, code=office_code, name=office_name: fetch_forecast(code, name),
                            )
                        )

                if prefecture_tiles:
                    sidebar_list.controls.append(
                        ft.ExpansionTile(
                            title=ft.Text(center_name, color="#FFFFFF", size=13),
                            subtitle=ft.Text(center_code, color="#A5D6A7", size=11),
                            icon_color="#C8E6C9",
                            collapsed_icon_color="#C8E6C9",
                            controls=prefecture_tiles,
                        )
                    )

            if "130000" in offices:
                fetch_forecast("130000", offices["130000"]["name"])

        except Exception as e:
            sidebar_list.controls.append(
                ft.Container(
                    padding=16,
                    content=ft.Text(f"地域リスト取得エラー:\n{e}", color="#FFCDD2", size=12),
                )
            )
            page.update()

    # 左サイドバー（フォレストグリーン背景）
    sidebar = ft.Container(
        width=230,
        bgcolor="#2E5A44",
        content=sidebar_list,
    )

    page.add(
        ft.Row(
            expand=True,
            spacing=0,
            controls=[
                sidebar,
                main_area,
            ],
        )
    )

    load_regions()


if __name__ == "__main__":
    ft.run(main)