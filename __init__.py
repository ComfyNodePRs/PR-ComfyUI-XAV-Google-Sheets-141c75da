import csv
import io
import re
import requests


class GoogleSheetsLoader:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "url": (
                    "STRING",
                    {
                        "multiline": False,
                        "default": "https://docs.google.com/spreadsheets/d/.../edit",
                        "tooltip": "In Google Sheets: Open Access -> Anyone with the link -> Copy link",
                    },
                ),
                "sheet_gid": (
                    "STRING",
                    {
                        "default": "0",
                        "tooltip": "Sheet gid (see URL when opening a specific sheet)",
                    },
                ),
            },
        }

    RETURN_TYPES = ("TABLE",)
    RETURN_NAMES = ("table",)
    FUNCTION = "load_sheet"
    CATEGORY = "XAV/google"

    def load_sheet(self, url: str, sheet_gid: str):
        # Извлекаем ID таблицы
        spreadsheet_id = self._extract_id(url)
        csv_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/export?format=csv&gid={sheet_gid}"

        response = requests.get(csv_url)
        response.raise_for_status()
        content = response.content.decode("utf-8")

        reader = csv.reader(io.StringIO(content))
        table = [row for row in reader]

        return (table,)

    def _extract_id(self, url: str) -> str:
        """Извлекает ID таблицы из различных форматов ссылки."""
        match = re.search(r"/d/([a-zA-Z0-9-_]+)", url)
        if match:
            return match.group(1)
        if re.match(r"^[a-zA-Z0-9-_]+$", url.strip()):
            return url.strip()
        raise ValueError(
            "Не удалось извлечь ID таблицы. Укажите полную ссылку или сам ID."
        )


class GoogleSheetsCellSelector:
    """Выбирает значение ячейки из матрицы, полученной GoogleSheetsLoader."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "table": ("TABLE",),
                "row": ("INT", {"default": 0, "min": 0, "step": 1}),
                "col": ("INT", {"default": 0, "min": 0, "step": 1}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("text",)
    FUNCTION = "select_cell"
    CATEGORY = "XAV/google"

    def select_cell(self, table: list, row: int, col: int) -> tuple[str]:
        try:
            value = table[row][col]
        except IndexError:
            value = ""
        return (str(value),)


# Регистрация нод
NODE_CLASS_MAPPINGS = {
    "XAVGoogleSheetsLoader": GoogleSheetsLoader,
    "XAVGoogleSheetsCellSelector": GoogleSheetsCellSelector,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "XAVGoogleSheetsLoader": "XAV Google Sheets Loader",
    "XAVGoogleSheetsCellSelector": "XAV Google Sheets Cell Selector",
}