# Neevo Propane

Интеграция Home Assistant для OtoData Neevo.

## Что изменено в версии 1.0.4
- Добавлен вход **по логину и паролю**
- Сохранён вход **по Base64 токену** для совместимости
- Выбор устройства в мастере настройки
- Интервал обновления теперь задаётся **сразу в часах**
- Диапазон интервала: **от 1 до 48 часов**
- Сенсоры:
  - Level (%)
  - Temperature (°C), если API отдаёт это поле

## Как использовать
1. Скопируйте файлы интеграции в `/config/custom_components/neevo_propane/`
2. Перезапустите Home Assistant
3. Откройте **Настройки → Устройства и службы → Добавить интеграцию → Neevo Propane**
4. Выберите способ входа:
   - **Логин и пароль** — рекомендуется
   - **Base64 токен** — старый вариант
5. Выберите ваше устройство
6. В **Параметрах** интеграции выберите интервал опроса от **1 ч** до **48 ч**

## Вход по логину и паролю
Интеграция сама создаёт заголовок `Authorization: Basic ...` из логина и пароля.

## Важно
Если раньше у вас появилась сущность вида `sensor.neevo_propane_none_level`, удалите старую интеграцию и добавьте её заново, выбрав реальное устройство.


## GitHub
Recommended repository description:

`Home Assistant integration for OtoData Neevo propane tanks with login/password auth, HACS support, and polling interval in hours.`

Recommended topics:
`home-assistant`, `hacs`, `neevo`, `otodata`, `propane`, `integration`

To publish a release:
1. Commit changes to `main`
2. Create tag `v1.0.4`
3. Push the tag
4. GitHub Actions will build and attach ZIP automatically
