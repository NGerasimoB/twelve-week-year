# Twelve Week Year

**Планирование на 12 недель с проверкой нагрузки и разбором результатов каждой недели.**

Codex · 2026.12.14 · [English](README.en.md)

[Возможности](#features) · [Установка](#install) · [Команды](#commands) · [FAQ](#faq)

<a name="features"></a>

## Что делает навык

```text
$twelve-week-year Распредели подготовку шести уроков на 12 недель при нагрузке 5 часов в неделю.
```

Недельный план с проверкой нагрузки и критерием готовности урока.

## Зачем это нужно

Если учесть только написание текста, на запись и проверку может не остаться времени. План показывает перегруженные недели до начала работы.

## Как это работает

1. Определи результат и дату старта.
2. Разложи действия по неделям и оцени длительность.
3. Сравни план и факт в конце недели.

<a name="install"></a>

## Установка

Скопируй в Codex:

```text
Установи в Codex навык из https://github.com/NGerasimoB/twelve-week-year, ветка main.
Перенеси содержимое корня с ресурсами, без .git, в $CODEX_HOME/skills/twelve-week-year/
(обычно ~/.codex/skills/twelve-week-year/). Сохрани локальные правки.
Проверь зависимости и доступность навыка. Не запускай рабочие задачи.
```

<details>
<summary><strong>Системные требования</strong></summary>

Codex · Windows / macOS / Linux

Python 3.11+. При отсутствии базы часовых поясов: python -m pip install tzdata. Укажи свою зону в zone, по умолчанию Asia/Yekaterinburg.

</details>

<details>
<summary><strong>Ручная установка</strong></summary>

Скачай и распакуй [ZIP](https://github.com/NGerasimoB/twelve-week-year/archive/refs/heads/main.zip) или выполни:

```sh
git clone --depth 1 https://github.com/NGerasimoB/twelve-week-year.git
```

Скопируй содержимое распакованной папки без `.git` в `$CODEX_HOME/skills/twelve-week-year/`. Обычный каталог Codex: `~/.codex`, на Windows `%USERPROFILE%\.codex`. Проверь путь: `skills/twelve-week-year/SKILL.md`.

</details>

<details>
<summary><strong>Проверка, обновление и удаление</strong></summary>

В новом чате набери `$twelve-week-year` и проверь, что навык появился в списке. Для обновления сохрани свои изменения и замени только папку навыка свежей копией. Для удаления убери эту папку и открой новый чат.

</details>

<a name="commands"></a>

## Готовые команды

| Запрос | Результат |
| :--- | :--- |
| `$twelve-week-year Проверь загрузку третьей недели` | Конфликт задач с доступным временем |
| `$twelve-week-year Подведи итоги недели по этим данным` | Выполнение плана и прогресс цели |
| `$twelve-week-year Пересмотри оставшиеся недели` | Изменения без переписывания прошедших недель |

<a name="faq"></a>

## FAQ

<details>
<summary><strong>Чем действия отличаются от цели?</strong></summary>

Две записи за неделю являются действиями. Готовый курс является результатом.

</details>

<details>
<summary><strong>Нужен ли дневник решений?</strong></summary>

Нет. Он полезен отдельно для фиксации причин пересмотра плана.

</details>

<details>
<summary><strong>История изменений</strong></summary>

2026.12.14 · Первая самостоятельная публикация этой сборки.

</details>

<details>
<summary><strong>Техническая документация</strong></summary>

- [SKILL.md](SKILL.md)
- [references/cycle.md](references/cycle.md)
- [references/week.md](references/week.md)
- [scripts/planner.py](scripts/planner.py)

</details>

<details>
<summary><strong>Лицензия и источники</strong></summary>

Отдельная лицензия на этот комплект не указана.

</details>

---

Автор сборки: [NGerasimoB](https://github.com/NGerasimoB) · [Каталог навыков](https://github.com/NGerasimoB#readme)
