import flet as ft
import requests

# 気象庁APIのエンドポイント
AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
WEATHER_ICON_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/img/{code}.svg"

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

# 気象庁サーバーにSVGが存在しないコードを、確実に存在する代表SVGコードへ変換する辞書
SVG_CODE_NORMALIZE_MAP = {
    # 晴れ系
    "100": "100", "123": "100", "124": "100", "130": "100", "131": "100",
    "101": "101", "132": "101",
    "102": "102", "103": "102", "106": "102", "107": "102", "108": "102", "120": "102", "121": "102", "140": "102",
    "104": "104", "105": "104", "160": "104", "170": "104",
    "110": "110", "111": "110",
    "112": "112", "113": "112", "114": "112", "118": "112", "119": "112", "122": "112", "125": "112", "126": "112", "127": "112", "128": "112",
    "115": "115", "116": "115", "117": "115", "181": "115",
    # 曇り系
    "200": "200", "209": "200", "231": "200",
    "201": "201", "223": "201",
    "202": "202", "203": "202", "206": "202", "207": "202", "208": "202", "220": "202", "221": "202", "240": "202",
    "204": "204", "205": "204", "250": "204", "260": "204", "270": "204",
    "210": "210", "211": "210",
    "212": "212", "213": "212", "214": "212", "218": "212", "219": "212", "222": "212", "224": "212", "225": "212", "226": "212",
    "215": "215", "216": "215", "217": "215", "228": "215", "229": "215", "230": "215", "281": "215",
    # 雨系
    "300": "300", "304": "300", "306": "300", "308": "300", "328": "300", "329": "300", "350": "300",
    "301": "301",
    "302": "302",
    "303": "303", "309": "303", "322": "303",
    "311": "311", "316": "311", "320": "311", "323": "311", "324": "311", "325": "311",
    "313": "313", "317": "313", "321": "313",
    "314": "314", "315": "314", "326": "314", "327": "314",
    "340": "400", "361": "411", "371": "413",
    # 雪系
    "400": "400", "405": "400", "406": "400", "407": "400", "425": "400", "426": "400", "427": "400", "450": "400",
    "401": "401",
    "402": "402",
    "403": "403", "409": "403",
    "411": "411", "420": "411",
    "413": "413", "421": "413",
    "414": "414", "422": "414", "423": "414", "424": "414",
}


def normalize_svg_code(raw_code: str) -> str:
    """気象庁の天気コードを確実にSVGが存在する代表コードに変換する"""
    if not raw_code:
        return "100"
    code = str(raw_code).strip()
    if code in SVG_CODE_NORMALIZE_MAP:
        return SVG_CODE_NORMALIZE_MAP[code]

    first = code[0]
    if first == "1":
        return "101" if "2" in code[1:] else ("102" if "3" in code[1:] else "100")
    elif first == "2":
        return "201" if "1" in code[1:] else ("202" if "3" in code[1:] else "200")
    elif first == "3":
        return "300"
    elif first == "4":
        return "400"
    return "100"


def build_fallback_icon(weather_text: str) -> ft.Control:
    """SVG取得失敗時のバックアップアイコン"""
    if "雪" in weather_text:
        return ft.Icon(ft.Icons.AC_UNIT, size=48, color="#29B6F6")
    if "雨" in weather_text:
        return ft.Icon(ft.Icons.UMBRELLA, size=48, color="#1E88E5")
    if "曇" in weather_text:
        return ft.Icon(ft.Icons.CLOUD, size=48, color="#9E9E9E")
    return ft.Icon(ft.Icons.WB_SUNNY, size=48, color="#FF9800")


def build_jma_weather_icon(weather_code: str, weather_text: str) -> ft.Control:
    """気象庁公式SVGアイコンを表示し、万が一失敗時は標準アイコンで補完する"""
    normalized_code = normalize_svg_code(weather_code)
    icon_url = WEATHER_ICON_URL_TEMPLATE.format(code=normalized_code)
    return ft.Image(
        src=icon_url,
        width=72,
        height=54,
        fit="contain",
        error_content=build_fallback_icon(weather_text),
    )


def compact_weather_text(raw_text: str) -> str:
    """天気テキスト内の不要な空白をすべて除去して詰める"""
    return "".join(raw_text.split())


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

    def create_weather_card(
        date_str: str,
        weather_code: str,
        weather_text: str,
        temp_min: str,
        temp_max: str,
    ) -> ft.Container:
        """1日分の天気予報カードを作成する（文字詰め・高さ統一調整済み）"""
        return ft.Container(
            col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
            bgcolor="#FFFFFF",
            border_radius=12,
            padding=12,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=4,
                color="#42000000",
                offset=ft.Offset(0, 2),
            ),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Text(
                        date_str,
                        size=13,
                        weight=ft.FontWeight.BOLD,
                        color="#1B3B2B",
                    ),
                    build_jma_weather_icon(weather_code, weather_text),
                    ft.Container(
                        height=36,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Text(
                            weather_text,
                            size=11,
                            weight=ft.FontWeight.W_500,
                            color="#2E5A44",
                            text_align=ft.TextAlign.CENTER,
                            max_lines=2,
                            overflow=ft.TextOverflow.ELLIPSIS,
                            style=ft.TextStyle(letter_spacing=-0.3),
                        ),
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=8,
                        controls=[
                            ft.Text(
                                f"{temp_min}℃",
                                size=12,
                                color="#1E88E5",
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text("/", size=12, color="#9E9E9E"),
                            ft.Text(
                                f"{temp_max}℃",
                                size=12,
                                color="#E53935",
                                weight=ft.FontWeight.BOLD,
                            ),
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
            short_codes_by_date = {}
            short_ts = data_json[0]["timeSeries"][0]
            short_area = short_ts["areas"][0]
            short_codes = short_area.get("weatherCodes", [])

            for idx, (dt_str, w_text) in enumerate(zip(short_ts["timeDefines"], short_area["weathers"])):
                d_key = dt_str[:10]
                short_weathers_by_date[d_key] = compact_weather_text(w_text)
                if idx < len(short_codes):
                    short_codes_by_date[d_key] = short_codes[idx]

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
                    cards.append(create_weather_card(date_only, w_code, weather_text, t_min, t_max))
            else:
                for dt_str, w_text in zip(short_ts["timeDefines"], short_area["weathers"]):
                    date_only = dt_str[:10]
                    w_code = short_codes_by_date.get(date_only, "100")
                    cards.append(create_weather_card(date_only, w_code, compact_weather_text(w_text), "", ""))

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