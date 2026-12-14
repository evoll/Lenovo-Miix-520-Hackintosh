# Lenovo Miix 520 Hackintosh — macOS 15 Sequoia

**Статус: исследование / pre-alpha. Загрузочная EFI ещё не собрана и не проверена.**

Проект подготовки воспроизводимой OpenCore EFI для Lenovo Miix 520-12IKB: Intel Core i7-8550U, UHD Graphics 620, 16 ГБ ОЗУ; установленные пользователем Intel BE200 (Wi-Fi/Bluetooth) и Fibocom L850-GL (LTE).

Цель — максимально нативное взаимодействие с macOS и минимум обоснованных патчей. Поддержка оборудования пока **не подтверждена тестированием**.

## Приоритеты
1. Безопасная загрузка macOS 15 Sequoia, ACPI, iGPU, аудио и питание.
2. Сенсорный экран, стилус, клавиатура, тачпад и сон.
3. Intel BE200 с системным меню Wi-Fi и интеграцией Bluetooth.
4. Исследование Fibocom L850-GL: PCIe/USB, LTE и GNSS.
5. Версионируемые Release/Debug сборки с автоматической проверкой.

Смотрите [матрицу совместимости](COMPATIBILITY.md), [аудит исходной Sonoma EFI](docs/SONOMA-BASELINE-AUDIT.md), [аудит kext и миграции](docs/KEXT-MIGRATION-AUDIT.md), [план сборки Sequoia Core](docs/SEQUOIA-CORE-MERGE-PLAN.md), [план](ROADMAP.md) и [источники](docs/SOURCES.md).

**Важно:** для достоверной EFI нужны дамп ACPI, версия BIOS, модель SSD и идентификаторы PCI/USB с реального устройства. Не публикуйте уникальные SMBIOS, серийные номера и IMEI. Создайте резервные копии Windows и раздела EFI. Лицензия Apple ограничивает использование macOS на устройствах сторонних производителей.
