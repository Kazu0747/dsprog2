import flet as ft
import requests

# 気象庁APIのエンドポイント
AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"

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


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.window.width = 1050
    page.window.height = 680

    # 上部ヘッダー（晴れマークを削除）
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
            ],
        ),
    )

    # 左側サイドバーのリストビュー
    sidebar_list = ft.ListView(
        expand=True,
        spacing=0,
        padding=0,
    )

    def on_select_region(area_code: str, area_name: str):
        """地域選択時の仮イベント（次のステップでAPI連携を実装）"""
        selected_area_label.value = f"{area_name}（{area_code}）を選択しました"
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
                                on_click=lambda e, code=office_code, name=office_name: on_select_region(code, name),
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