
import json
import os
import re
import uuid

from modules.utils import get_app_subdir


DEFAULT_TEMPLATE_ID = "default"

DEFAULT_TEMPLATE = {
    "id": DEFAULT_TEMPLATE_ID,
    "name": "默认模板",
    "content": (
        "原视频作者：{{channel}}\n"
        "原视频发布日期：{{upload_date}}\n"
        "原视频链接：{{url}}\n\n"
        "{{description_translated}}"
    )
}

VARIABLE_PATTERN = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")

SUPPORTED_VARIABLES = {
    "title",
    "title_translated",
    "channel",
    "upload_date",
    "url",
    "description_original",
    "description_translated",
}


def get_template_file_path():
    return os.path.join(
        get_app_subdir("config"),
        "description_templates.json"
    )


def load_description_templates():
    path = get_template_file_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)

    if not os.path.isfile(path):
        data = {
            "default_template_id": DEFAULT_TEMPLATE_ID,
            "templates": [DEFAULT_TEMPLATE]
        }
        save_description_templates(data)
        return data

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            raise ValueError("模板配置格式错误")

        templates = data.get("templates")
        if not isinstance(templates, list):
            raise ValueError("模板列表格式错误")

        valid_templates = [
            item for item in templates
            if isinstance(item, dict)
            and item.get("id")
            and isinstance(item.get("name"), str)
            and isinstance(item.get("content"), str)
        ]

        if not valid_templates:
            valid_templates = [DEFAULT_TEMPLATE]

        data["templates"] = valid_templates

        if data.get("default_template_id") not in {
            item["id"] for item in valid_templates
        }:
            data["default_template_id"] = valid_templates[0]["id"]

        return data

    except Exception:
        return {
            "default_template_id": DEFAULT_TEMPLATE_ID,
            "templates": [DEFAULT_TEMPLATE]
        }


def save_description_templates(data):
    path = get_template_file_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)

    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    os.replace(temp_path, path)


def render_description_template(template_text, variables):
    if not isinstance(template_text, str):
        return ""

    variables = variables if isinstance(variables, dict) else {}

    safe_variables = {
        key: str(variables.get(key) or "")
        for key in SUPPORTED_VARIABLES
    }

    upload_date = safe_variables.get('upload_date', '')
    if len(upload_date) == 8 and upload_date.isdigit():
        safe_variables['upload_date'] = (
            f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:8]}"
        )

    return VARIABLE_PATTERN.sub(
        lambda match: safe_variables.get(match.group(1), ""),
        template_text
    )


def get_description_template(template_id=None):
    data = load_description_templates()

    if not template_id:
        template_id = data["default_template_id"]

    for template in data["templates"]:
        if template["id"] == template_id:
            return template

    return data["templates"][0]
