# Калькулятор личных финансов

Консольное приложение на Python принимает доходы и расходы в рублях, показывает историю и рассчитывает баланс. История хранится в памяти до выхода из программы.

## План практической работы

| Шаг | Действие | Что проверяем |
| --- | --- | --- |
| 1 | Разработка калькулятора и тестов | Операции, история, точный расчёт копеек и обработка неверного ввода. |
| 2 | Публикация исходников в GitHub | Репозиторий можно клонировать и запустить с Python 3.10 или новее. |
| 3 | Настройка GitHub Actions | К каждому push в `main` запускаются тесты. После успешных тестов публикуется релиз этого коммита. |
| 4 | Настройка Ubuntu‑ВМ | Таймер `systemd` забирает опубликованный релиз, проверяет SHA-256 и обновляет приложение. |
| 5 | Демонстрация поставки | Успешный коммит доходит до ВМ. При падении тестов новая версия не появляется. |

## Локальный запуск

```bash
git clone https://github.com/dank0rr/finance-calculator.git
cd finance-calculator
python3 -m unittest -v
python3 calculator.py
```

В Windows можно использовать `py -3` вместо `python3`. Сторонние Python-пакеты не нужны. Для демонстрации внесите доход `1000`, расход `250,50` и расход `49,50`. Итоги покажут доходы `1000.00`, расходы `300.00`, баланс `700.00`.

## Что делает GitHub Actions

Workflow **Test and publish** запускает `unittest` при push в `main` и при pull request в `main`. Задание `publish` выполняется только после успешного `test` в пайплайне ветки `main`, запущенном push. Оно создаёт релиз `prod-<SHA коммита>` с файлами `calculator.py` и `calculator.py.sha256`.

В публичном проекте задания выполняются на раннерах GitHub. Ubuntu‑ВМ каждые две минуты проверяет последний опубликованный релиз через исходящий HTTPS. Таймер и скрипт обновления входят в репозиторий. Для ВМ с исходящим доступом к GitHub установка занимает один раз. [GitHub Actions](https://github.com/dank0rr/finance-calculator/actions) · [Релизы](https://github.com/dank0rr/finance-calculator/releases)

## Настройка Ubuntu‑ВМ

Выполните в терминале Ubuntu. Первый релиз должен быть опубликован в GitHub.

```bash
sudo apt-get update
sudo apt-get install -y git python3 ca-certificates
git clone https://github.com/dank0rr/finance-calculator.git
cd finance-calculator

sudo useradd --system --no-create-home --shell /usr/sbin/nologin finance-calculator
sudo install -D -m 0644 deploy/sync_release.py /usr/local/lib/finance-calculator/sync_release.py
sudo install -m 0644 deploy/finance-calculator-sync.service /etc/systemd/system/
sudo install -m 0644 deploy/finance-calculator-sync.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start finance-calculator-sync.service
sudo systemctl enable --now finance-calculator-sync.timer
```

Запуск и проверка версии на ВМ:

```bash
sudo journalctl -u finance-calculator-sync.service -n 15 --no-pager
systemctl list-timers finance-calculator-sync.timer
sha256sum /var/lib/finance-calculator/calculator.py
python3 /var/lib/finance-calculator/calculator.py
```

Журнал обновления содержит тег релиза и SHA-256 установленного файла. Если загрузка прервётся или проверка SHA-256 завершится ошибкой, скрипт сохранит установленную версию и попробует обновиться при следующем запуске таймера.

## Демонстрация на защите

1. Запустите калькулятор на ВМ, добавьте операции и покажите баланс и историю.
2. В локальном клоне измените заголовок меню, выполните `git add calculator.py`, `git commit` и `git push`. Покажите зелёные задания `test` и `publish` в Actions, новый релиз и изменившийся заголовок на ВМ после срабатывания таймера.
3. В отдельном демонстрационном коммите замените в формуле баланса вычитание на сложение и сделайте push. Покажите упавший `test`, пропущенный `publish` и сохранение прежнего SHA-256 на ВМ. Отмените этот коммит через `git revert HEAD` и отправьте исправление.
