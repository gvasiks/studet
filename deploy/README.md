# Выкладка сайта на свой сервер

Сайт ставится на виртуальный сервер владельца (Ubuntu 24.04, регион ЕС). На
том же сервере работает телеграм-бот — выкладка его не трогает.

Все команды ниже выполняются **на сервере**, под `root`, по SSH. Идите по
шагам по порядку; после каждого шага есть проверка — если она не сходится,
остановитесь и не идите дальше.

## Как это устроено

```
интернет ──► Caddy (порты 80 и 443, сертификат HTTPS) ──► сайт (127.0.0.1:3000)
```

- **Caddy** — веб-сервер. Сам получает и продлевает сертификат.
- **Сайт** — процесс Node.js под отдельным пользователем `studypick` без
  прав администратора. За ним следит systemd: поднимает при старте сервера
  и после сбоя.
- **База** остаётся в Supabase. На сервере нет ничего, чего нет в
  репозитории или в Supabase, кроме одного файла настроек.

| Что | Где на сервере |
|---|---|
| Код сайта | `/srv/studypick/app` |
| Настройки | `/etc/studypick/env` |
| Node.js для сайта | `/opt/node24` |
| Служба | `/etc/systemd/system/studypick.service` |
| Настройка Caddy | `/etc/caddy/Caddyfile` |
| Журнал запросов (14 дней) | `/var/log/caddy/studypick-access.log`, удаление — `/etc/logrotate.d/studypick` |

## Чем жертвуем

- Один сервер — одна точка отказа. Если он недоступен, недоступен сайт.
- Систему обновляете вы (в Ubuntu обновления безопасности ставятся сами,
  но перезагружать сервер после обновления ядра надо руками).
- Во время обновления сайта (около минуты) он может отвечать ошибками.
- Июльский пик надо проверить нагрузкой в июне — так записано в правилах
  проекта.

## Шаг 1. Отдельный Node.js для сайта

На сервере уже стоит Node.js 20 — им пользуется бот, его не трогаем. Его
поддержка закончилась в 2026 году, поэтому сайту ставится свой Node.js 24
в отдельную папку.

```
cd /tmp
curl -fsSLO https://nodejs.org/dist/v24.21.0/node-v24.21.0-linux-x64.tar.xz
curl -fsSLO https://nodejs.org/dist/v24.21.0/SHASUMS256.txt
sha256sum -c --ignore-missing SHASUMS256.txt
```

Последняя команда должна ответить `node-v24.21.0-linux-x64.tar.xz: OK`.
Если ответ другой — файл скачался с ошибкой, дальше не идти. (Контрольная
сумма на 2026-10-09 начиналась с `fd8e59d5` и заканчивалась на `cb2d6`.)

```
tar -xJf node-v24.21.0-linux-x64.tar.xz -C /opt
ln -sfn /opt/node-v24.21.0-linux-x64 /opt/node24
/opt/node24/bin/node -v
```

Проверка: напечатано `v24.21.0`. Команда `node -v` без пути по-прежнему
показывает `v20…` — так и должно быть.

## Шаг 2. Пользователь и папки

```
useradd --system --create-home --home-dir /srv/studypick --shell /usr/sbin/nologin studypick
mkdir -p /etc/studypick
apt update
apt install -y git
```

## Шаг 3. Код

```
runuser -u studypick -- git clone https://github.com/gvasiks/studet.git /srv/studypick/app
```

Проверка: `ls /srv/studypick/app/deploy` показывает этот файл.

## Шаг 4. Настройки

```
cp /srv/studypick/app/deploy/env.example /etc/studypick/env
nano /etc/studypick/env
```

Заполните две пустые строки — адрес базы и публичный ключ. Значения те же,
что в `.env.local` на вашем компьютере (`NEXT_PUBLIC_SUPABASE_URL` и
`NEXT_PUBLIC_SUPABASE_ANON_KEY`). Остальное уже заполнено.

**Не добавляйте** в этот файл служебный ключ базы (`SUPABASE_SERVICE_ROLE_KEY`).
Флаг предпросмотра стран (`NEXT_PUBLIC_PREVIEW_COUNTRIES`) допустим только пока
сайт закрыт — см. раздел «Литва на закрытой выкладке» ниже.

```
chown root:studypick /etc/studypick/env
chmod 640 /etc/studypick/env
```

## Шаг 5. Служба и первая сборка

```
cp /srv/studypick/app/deploy/studypick.service /etc/systemd/system/studypick.service
systemctl daemon-reload
systemctl enable studypick
bash /srv/studypick/app/deploy/update.sh
```

Скрипт ставит зависимости, собирает сайт и запускает службу; первая сборка
занимает несколько минут.

Проверка: в конце написано «Готово: сайт отвечает». Ещё одна:

```
curl -s http://127.0.0.1:3000/robots.txt
```

Должно быть `Disallow: /` — сайт закрыт от поисковиков.

Если скрипт остановился со словами «Сборка остановлена» — в файле настроек
чего-то не хватает, в сообщении сказано чего.

## Шаг 6. Веб-сервер

```
apt install -y caddy
cp /srv/studypick/app/deploy/Caddyfile /etc/caddy/Caddyfile
install -d -o caddy -g caddy /var/log/caddy
cp /srv/studypick/app/deploy/logrotate-studypick /etc/logrotate.d/studypick
```

Caddy пишет журнал запросов (IP, время, адрес, браузер) в
`/var/log/caddy/studypick-access.log`, а `logrotate` раз в день удаляет всё
старше 14 дней. Этот срок обещан в политике конфиденциальности — не меняйте
его, не поменяв политику.

Пока домен не указывает на сервер, Caddy не сможет получить сертификат —
поэтому сначала шаг 7, потом перезапуск Caddy.

## Шаг 7. Домен

У регистратора домена (`eu.myzone.app`) в разделе DNS создайте две записи
типа **A**:

| Имя | Значение |
|---|---|
| `studypick.eu` (или `@`) | IPv4-адрес сервера из панели провайдера |
| `www` | тот же адрес |

Запись типа A для самого домена у регистратора уже есть (она ведёт на его
страницу-заглушку) — её надо **изменить**, а не добавить вторую рядом.

Изменение расходится от нескольких минут до нескольких часов. Проверка на
сервере:

```
getent hosts studypick.eu
```

Когда команда показывает адрес вашего сервера:

```
systemctl restart caddy
systemctl --no-pager --lines=15 status caddy
```

Проверка: с любого компьютера открывается `https://studypick.eu/lv`, в
адресной строке — замок.

Если на вашем компьютере ещё час открывается страница регистратора, хотя на
сервере команда выше уже показывает новый адрес, — это домашний роутер
помнит старый. Режим инкогнито тут не помогает; проверьте с телефона через
мобильный интернет или подождите.

## Шаг 8. Пароль на время закрытой выкладки (советую)

Запрет для поисковиков не мешает открыть сайт человеку, который знает
адрес. Чтобы до запуска его видели только вы и участники закрытой проверки:

```
caddy hash-password
```

Введите пароль дважды, скопируйте строку, которая начинается с `$2a$`.

```
nano /etc/caddy/Caddyfile
```

В блоке `basicauth` уберите три решётки и вставьте строку вместо слова
`ХЕШ`. Затем:

```
systemctl reload caddy
```

Проверка: сайт спрашивает имя (`studypick`) и пароль.

## Шаг 9. Сетевой экран (по желанию)

Сначала посмотрите, что уже настроено:

```
ufw status
```

Если написано `Status: inactive` и вы хотите его включить — **сначала**
разрешите SSH, иначе закроете себе вход на сервер (спасёт только консоль
VNC в панели провайдера):

```
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable
```

Если не уверены, как устроен вход на сервер, — пропустите этот шаг.

## Обновление сайта

После каждого изменения в репозитории:

```
bash /srv/studypick/app/deploy/update.sh
```

## Данные в каталоге обновляются не мгновенно

Список программ сайт держит в памяти и перечитывает из базы раз в пять минут.
После сбора данных или подтверждения факта в Supabase Studio каталог и «Мой
список» покажут изменение в течение этого времени, страница программы и
калькулятор — тоже. Если нужно увидеть изменение немедленно:

```
systemctl restart studypick
```

## Если что-то не работает

| Что видно | Где смотреть |
|---|---|
| Сайт не открывается вовсе | `systemctl status caddy` и `journalctl -u caddy -n 50 --no-pager` |
| Открывается ошибка 502 | сайт не запущен: `systemctl status studypick`. Если служба ни разу не стартовала — сборка не дошла до конца: запустите `update.sh` ещё раз и прочитайте последние строки |
| Сборка падает с `Invalid supabaseUrl` | в `/etc/studypick/env` в строке адреса базы стоит не адрес (нет `https://`, перепутаны две строки, кавычки) |
| Замка нет, сертификат не получен | домен ещё не указывает на сервер: `getent hosts studypick.eu` |
| Бот перестал работать | выкладка его не трогает; проверьте, что `node -v` по-прежнему `v20…` |

## Журнал запросов и запрет TRACE на уже работающем сервере (с 2026-10-15)

Если сайт выложен раньше 15 октября 2026 года, журнала запросов на сервере
нет, а политика конфиденциальности теперь обещает его с хранением 14 дней.
**Не копируйте Caddyfile из репозитория поверх своего** — в своём у вас хеш
пароля. Добавьте блок руками:

```
nano /etc/caddy/Caddyfile
```

Внутрь блока `studypick.eu { … }`, сразу после строки `reverse_proxy 127.0.0.1:3000`:

```
	@trace method TRACE
	respond @trace 405

	log {
		output file /var/log/caddy/studypick-access.log {
			roll_disabled
		}
	}
```

Затем:

```
install -d -o caddy -g caddy /var/log/caddy
cp /srv/studypick/app/deploy/logrotate-studypick /etc/logrotate.d/studypick
caddy validate --config /etc/caddy/Caddyfile
chown -R caddy:caddy /var/log/caddy
systemctl reload caddy
logrotate --debug /etc/logrotate.d/studypick
```

`caddy validate` должен закончиться словом `Valid configuration`. **`chown` после
неё обязателен:** проверка запускается от root и сама создаёт файл журнала —
файл root, Caddy (пользователь `caddy`) не может его открыть, и `reload` падает с
`permission denied` (так было на сервере 18 и 24 октября 2026). Если `reload`
завис (`systemctl status caddy` показывает `reloading`), сбросьте его полным
перезапуском: `systemctl restart caddy`.
`logrotate --debug` ничего не меняет, только показывает, что будет делать.
Проверка TRACE: `curl -s -o /dev/null -w '%{http_code}\n' -X TRACE https://studypick.eu/` отвечает `405`.
Пока сайт закрыт паролем (шаг 8), без пароля ответ будет `401` — Caddy сначала
спрашивает пароль; проверяйте с ним: `curl -s -o /dev/null -w '%{http_code}\n' -X TRACE -u ЛОГИН https://studypick.eu/`
(пароль curl спросит сам) — должно быть `405`. Что блок вообще есть:
`grep -n "trace\|log {" /etc/caddy/Caddyfile`.

Проверка: откройте сайт и выполните `tail -n 1 /var/log/caddy/studypick-access.log` —
появится строка о запросе.

## Ограничения службы (с 2026-11-18)

В `deploy/studypick.service` добавлены ограничения: файловая система для сайта
только на чтение, кроме `.next`, нет доступа к устройствам и настройкам ядра,
нет особых прав root (проверка безопасности 2026-11-16, находка 6). `update.sh`
файл службы **не копирует** — на сервере, где сайт уже стоит, это делается
руками, один раз. Все команды — под root.

1. Обновить код и запомнить оценку до правки:

```
bash /srv/studypick/app/deploy/update.sh
systemd-analyze security studypick | tail -n 1
```

Последняя строка — «→ Overall exposure level for studypick.service: <число> …».
Запишите число.

2. Проверить новый файл службы и поставить его:

```
systemd-analyze verify /srv/studypick/app/deploy/studypick.service
cp /srv/studypick/app/deploy/studypick.service /etc/systemd/system/studypick.service
systemctl daemon-reload
systemctl restart studypick
```

`verify` ничего не печатает, если всё в порядке. Предупреждения о других службах
сервера (не `studypick`) к делу не относятся.

3. Проверить, что сайт работает:

```
systemctl status studypick --no-pager | head -n 5
journalctl -u studypick -n 30 --no-pager
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/lv
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/lv/programmes
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/lv/programmes/lu/economics/calculator
```

В `status` — `active (running)`; в журнале нет `EACCES`, `EROFS`, `read-only file
system`, `Operation not permitted`; три `curl` отвечают `200`.

4. Проверить, что ограничения действуют:

```
systemd-analyze security studypick | tail -n 1
systemctl show studypick -p ProtectSystem -p ReadWritePaths -p CapabilityBoundingSet
```

Число «exposure» должно стать заметно меньше записанного в шаге 1 — пришлите
оба числа. В `show` — `ProtectSystem=strict`, `ReadWritePaths=/srv/studypick/app/.next`
и пустой `CapabilityBoundingSet=`.

5. Проверить, что следующее обновление тоже проходит:

```
bash /srv/studypick/app/deploy/update.sh
```

В конце — «Готово: сайт отвечает».

**Если сайт не стартовал** (`status` — `failed`, `curl` — `000` или `502`):
вернуть прежний файл службы и прислать последние 50 строк журнала:

```
git -C /srv/studypick/app log --oneline -1 -- deploy/studypick.service
git -C /srv/studypick/app show <хеш из строки выше>~1:deploy/studypick.service > /etc/systemd/system/studypick.service
systemctl daemon-reload
systemctl restart studypick
journalctl -u studypick -n 50 --no-pager
```

## Литва на закрытой выкладке

Литва запускается позже Латвии, и до своего запуска её адреса (`/lt`, `/en-lt`,
`/lv-lt`) на сайте не существуют. Пока сайт закрыт паролем, её можно показать
себе и участникам закрытой проверки (решение владельца 2026-10-10). Под root:

```
echo 'NEXT_PUBLIC_PREVIEW_COUNTRIES=1' >> /etc/studypick/env
bash /srv/studypick/app/deploy/update.sh
```

После этого Литва открывается по адресу `https://studypick.eu/lt`, а в подвале
страниц появляется переключатель страны. Чтобы спрятать её обратно — удалить
эту строку из файла (`nano /etc/studypick/env`) и снова запустить обновление.

Флаг действует при сборке, поэтому без `update.sh` ничего не изменится.
С открытым сайтом он несовместим: сборка без `SITE_CLOSED=1`, но с флагом,
остановится с объяснением — недостроенная страна не выйдет к посетителям
по забывчивости.

## День запуска

Что сделать до этого дня, по датам, — `docs/checks/LAUNCH-SHEET-2027-01-05.md`.

Порядок важен: сначала собрать открытую версию **за паролем**, проверить её, и
только потом снять пароль. Если снять пароль раньше, на время сборки все увидят
закрытую версию с Литвой, а если сборка упадёт — она так и останется видна.

**Накануне (4 января).** Код должен быть на GitHub: сервер берёт его оттуда.
Обновить сайт ещё закрытым и убедиться, что обновление проходит:

```
bash /srv/studypick/app/deploy/update.sh
```

Если после обновлений Ubuntu просит перезагрузки (`ls /var/run/reboot-required`
показывает файл), перезагрузить сервер тоже накануне, а не в день запуска; после
этого проверить, что работают и сайт, и бот.

**1. Настройки.** Сохранить копию и открыть файл:

```
cp -p /etc/studypick/env /etc/studypick/env.before-launch
nano /etc/studypick/env
```

- убрать строку `SITE_CLOSED=1`;
- убрать строку `NEXT_PUBLIC_PREVIEW_COUNTRIES=1`, если она есть (Литва ещё не
  запущена; забудете — сборка остановится и скажет об этом);
- добавить `NEXT_PUBLIC_POSTHOG_KEY=…` (счётчик посещений);
- проверить, что заданы `PRIVACY_CONTROLLER_NAME`, `PRIVACY_CONTACT_EMAIL` и
  `PRIVACY_ENFORCE=1`: без первых двух в политике видны заглушки.

**2. Сборка. Пароль ещё включён.**

```
bash /srv/studypick/app/deploy/update.sh
```

В конце — «Готово: сайт отвечает». Если сборка не прошла, снаружи ничего не
изменилось: прочитать причину, исправить, запустить снова.

**3. Проверка изнутри сервера** — посетители сайт ещё не видят:

```
/opt/node24/bin/node /srv/studypick/app/scripts/check-live.mjs http://127.0.0.1:3000
```

Должно быть «Всё в порядке»; строка «НЕТ» говорит, что именно не так. Скрипт
только читает страницы. Затем открыть
`https://studypick.eu/lv/privacy` в браузере (с паролем) — в политике стоит имя
оператора. Не сходится — пароль не снимать.

**4. Снять пароль.** В `/etc/caddy/Caddyfile` вернуть решётки перед тремя строками
блока `basicauth` (хеш не удалять, он пригодится в шаге «Если что-то не так»):

```
nano /etc/caddy/Caddyfile
systemctl reload caddy
```

**5. Проверка снаружи** — с телефона через мобильный интернет:
`https://studypick.eu/lv` открывается без пароля, работают каталог, карточка
программы и анкета. В PostHog (Activity) появились просмотры страниц. Отправить
себе в мессенджере ссылку на программу: под ней должна быть синяя картинка
StudyPick. С компьютера, из папки проекта, — та же проверка, но снаружи:

```
node scripts/check-live.mjs
```

**6. Поисковики.** В Google Search Console добавить ресурс типа «Домен»
`studypick.eu`, подтвердить его записью TXT у регистратора (`eu.myzone.app`) и в
разделе «Файлы Sitemap» отправить `https://studypick.eu/sitemap.xml`. Ресурс и
запись TXT можно сделать заранее, карту сайта — только после шага 4.

**Если что-то не так после открытия.** Самое быстрое — снова закрыть сайт паролем:
убрать решётки у `basicauth` и выполнить `systemctl reload caddy`. Вернуть и
прежние настройки — если нужна закрытая версия целиком:

```
cp -p /etc/studypick/env.before-launch /etc/studypick/env
bash /srv/studypick/app/deploy/update.sh
```

Пароль включать первым, настройки возвращать вторым: в них снова есть Литва.
Закрывать надолго не стоит — поисковики, получая отказ, убирают страницы из выдачи.

Что ещё проверить в политике и в PostHog — `docs/PRIVACY-CHECKLIST.md`, раздел 4.
