# 🌊 GitHub Copilot Auto-Allower
## VS Code Allow & Continue Button Detector
### Dark Liquid Glass Edition

A premium Python automation tool that automatically detects and clicks "Allow" and "Continue" buttons in Visual Studio Code with a stunning **Dark Liquid Glass Design** user interface.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)

---

## ✨ Features

### 🎯 Core Functionality
- **Automatic Button Detection** - Intelligently detects "Allow" and "Continue" buttons in VS Code
- **Background Clicks** - Clicks without moving your mouse cursor using Windows API
- **Works in Background** - Operates even when VS Code is minimized or hidden
- **Template Matching** - Uses OpenCV for accurate button recognition
- **Configurable Detection** - Adjustable sensitivity and detection intervals

### 🎨 Dark Liquid Glass Design
- **Modern Glass UI** - Stunning glassmorphism effects with transparency and depth
- **Dark Theme** - Deep blacks with elegant glass panels for comfortable viewing
- **Cyan Accents** (#00d4ff) - Beautiful accent colors for interactive elements
- **Modern Typography** - Clean Segoe UI font family throughout
- **Smooth Animations** - Hover effects and transitions on all interactive elements
- **Live Status Indicators** - Color-coded status with real-time updates
- **Custom Toggle Switches** - Premium toggle switches instead of standard checkboxes
- **Modal Dialogs** - Consistent design across all popup windows

### 🚀 Deployment Options
- **GUI Mode** - Full-featured desktop application with liquid glass interface
- **System Tray Mode** - Minimalist system tray application
- **Silent Mode** - Runs completely hidden without any windows
- **Auto-Start Support** - Optional Windows startup integration

---

## 📋 Requirements

- **OS**: Windows 10/11
- **Python**: 3.8 or higher
- **VS Code**: Any recent version

---

## 🔧 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/EvgeniiBorvinskii/github-copilot-autoallower.git
   cd github-copilot-autoallower
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation**
   ```bash
   python allow_detector.py --help
   ```

---

## 🚀 Usage

### 🎨 GUI Mode (Recommended)

Launch the application with the full Dark Liquid Glass UI:

**Using BAT file (simplest):**
```bash
run_detector.bat
```

**Using PowerShell:**
```powershell
.\run_detector.ps1
```

**Using Python directly:**
```bash
pythonw allow_detector.py
```

#### How to Use GUI:
1. 🎯 Ensure Visual Studio Code is running (can be minimized)
2. 🔘 **Toggle "Background Clicks" to ON** (enabled by default)
3. ▶️ Click **"START DETECTION"** to begin monitoring
4. ✅ The program will automatically detect and click Allow/Continue buttons
5. ⏸️ Click **"STOP DETECTION"** to pause monitoring

### 📍 System Tray Mode

Run the detector in system tray for minimal footprint:

**Using BAT file:**
```bash
run_tray.bat
```

**Using PowerShell:**
```powershell
.\run_tray.ps1
```

**Using Python directly:**
```bash
pythonw allow_detector_tray.py
```

#### Tray Features:
- 🖱️ **Right-click** the tray icon to open menu
- ✅ **Activate/Deactivate** - Toggle detection on/off
- 📊 **Status** - View current status
- ⚙️ **Add to Startup** - Auto-start with Windows
- 🗑️ **Remove from Startup** - Disable auto-start
- ❌ **Exit** - Close the application

---

## ⚙️ Configuration

### Detection Settings

Access settings through the GUI **"SETTINGS"** button:

- **Detection Interval** (0.5 - 10.0 seconds)
  - How often to check for buttons
  - Default: 2.0 seconds
  - Lower = faster response, higher CPU usage

- **Confidence Threshold** (0.1 - 1.0)
  - How confident the detector must be to click
  - Default: 0.8 (80% confidence)
  - Higher = fewer false positives, may miss some buttons

### Background Click Mode

- **ON** (Recommended): Clicks without moving cursor using Windows API
- **OFF**: Moves cursor to button location and clicks normally

### Template Customization

Place custom button template images in the `templates/` folder:
- `allow_button.png` - Normal Allow button
- `allow_button_hover.png` - Hovered Allow button
- `continue_button.png` - Normal Continue button
- `continue_button_hover.png` - Hovered Continue button

---

## 📁 Project Structure

```
github-copilot-autoallower/
│
├── allow_detector.py           # Main GUI application
├── allow_detector_tray.py      # System tray version
├── create_template.py          # Template creation utility
├── showcase_design.py          # Design showcase/demo
│
├── run_detector.bat            # Windows BAT launcher (GUI)
├── run_detector.ps1            # PowerShell launcher (GUI)
├── run_tray.bat                # Windows BAT launcher (Tray)
├── run_tray.ps1                # PowerShell launcher (Tray)
│
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
└── templates/                  # Button template images
    ├── allow_button.png
    ├── allow_button_hover.png
    ├── continue_button.png
    └── continue_button_hover.png
```

---

## 🛠️ Technical Details

### Detection Methods

1. **Template Matching** (Primary)
   - Uses OpenCV's `cv2.matchTemplate()`
   - Matches button images with high accuracy
   - Supports hover states and theme variations

2. **Text Recognition** (Fallback)
   - Pattern-based text detection
   - Works when templates are unavailable
   - Identifies button-like regions with text patterns

### Window Capture

- Uses `PrintWindow` API for background capture
- Works with minimized and hidden windows
- Fallback to `pyautogui` screenshot if needed

### Clicking Mechanism

- **Background Mode**: `PostMessage` API sends click messages directly
- **Normal Mode**: `pyautogui.click()` moves cursor and clicks
- Includes anti-detection delays

---

## 🔍 Troubleshooting

### Application Not Starting
- Check Python installation: `python --version`
- Verify dependencies: `pip install -r requirements.txt`
- Check Python path in BAT/PS1 files

### Buttons Not Being Detected
- Lower the confidence threshold in settings
- Add custom button templates to `templates/` folder
- Check `allow_detector.log` for error messages
- Ensure VS Code window is not completely obscured

### Command Window Appears
- Use `pythonw.exe` instead of `python.exe`
- Use the provided BAT or PS1 launchers
- BAT/PS1 files are already configured for silent mode

### High CPU Usage
- Increase detection interval in settings
- Close other heavy applications
- Update graphics drivers

---

## 📝 Logging

Logs are saved to `allow_detector.log` in the application directory:
- Detection events
- Button clicks
- Errors and warnings
- Configuration changes

View logs to troubleshoot issues or monitor activity.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **OpenCV** - Computer vision library for template matching
- **pyautogui** - Mouse automation and screenshots
- **pywin32** - Windows API integration
- **pystray** - System tray functionality
- **Pillow** - Image processing

---

## 👤 Author

**Evgenii Borvinskii**
- GitHub: [@EvgeniiBorvinskii](https://github.com/EvgeniiBorvinskii)

---

## 🌟 Star History

If you find this project helpful, please consider giving it a star! ⭐

---

## 📮 Support

For issues, questions, or suggestions:
- Open an [Issue](https://github.com/EvgeniiBorvinskii/github-copilot-autoallower/issues)
- Check existing issues first
- Provide detailed information for faster resolution

---

## 🔮 Future Enhancements

- [ ] Multi-monitor support
- [ ] Custom hotkey configuration
- [ ] Additional language support
- [ ] Cross-platform compatibility (macOS, Linux)
- [ ] Machine learning-based detection
- [ ] Cloud-based template sharing
- [ ] Dark/Light theme toggle
- [ ] Statistics and analytics dashboard

---

<div align="center">

### Made with ❤️ and Dark Liquid Glass ✨

**[⬆ Back to Top](#-github-copilot-auto-allower)**

</div>
3. ▶️ Нажмите большую кнопку **"START DETECTION"**
4. 📊 Наблюдайте за статусом: **● OFFLINE** → **● ONLINE**
5. ✨ Программа будет автоматически находить и нажимать кнопки "Allow" и "Continue"
6. 🛑 Нажмите **"STOP DETECTION"** для остановки

**Дополнительные функции UI:**
- 🎛️ Кнопка **"SETTINGS"** - настройка интервалов и порогов обнаружения
- ℹ️ Кнопка **"INFO"** - подробная справка по использованию
- 🎨 Современные hover-эффекты на всех элементах
- 🌊 Жидкий стеклянный дизайн с глубиной

### Консольный режим

Для запуска без графического интерфейса:

```powershell
python allow_detector.py --no-gui
```

Для остановки нажмите `Ctrl+C`.

## 🎨 **Dark Liquid Glass Design Showcase**

### 🌊 **Дизайн-элементы:**
- **Глубокий черный фон** (#0a0a0a) для максимального контраста
- **Стеклянные панели** (#1a1a1a) с эффектом прозрачности
- **Цианово-синие акценты** (#00d4ff) для важных элементов
- **Живые индикаторы статуса** с цветовой кодировкой:
  - 🔴 **● OFFLINE** (красный) - программа остановлена
  - 🟢 **● ONLINE** (зеленый) - программа работает
- **Современная типографика** Segoe UI для максимальной читаемости

### 🎛️ **Интерактивные элементы:**
- **Кастомные переключатели** ON/OFF вместо стандартных чекбоксов
- **Плавные hover-эффекты** на всех кнопках
- **Модальные окна** с тем же стеклянным дизайном
- **Анимированные слайдеры** в настройках
- **Градиентные кнопки** с реакцией на наведение

## Как это работает

1. **Обнаружение окна VS Code**: Программа находит окно Visual Studio Code (даже если оно свернуто)
2. **Захват экрана в фоне**: Делает скриншот окна VS Code используя Windows API без влияния на другие приложения
3. **Обнаружение кнопок**: Использует компьютерное зрение (OpenCV) для поиска кнопок "Allow" и "Continue"
4. **Фоновое нажатие**: При обнаружении кнопки отправляет сообщение напрямую окну VS Code без перемещения курсора мыши

### Поддерживаемые кнопки:
- **Allow** (разрешить)
- **Continue** (продолжить)
- Поддерживает разные регистры: allow, ALLOW, continue, CONTINUE

### Новые возможности:
- **Фоновые клики**: Кнопки нажимаются без перемещения мыши
- **Работа в фоне**: VS Code может быть свернуто или скрыто за другими окнами
- **Захват окна**: Снимает содержимое окна даже когда оно не на переднем плане

## Структура проекта

```
Allow button detector/
├── allow_detector.py      # Основной файл программы
├── requirements.txt       # Python зависимости
├── templates/            # Шаблоны кнопок (создается автоматически)
├── allow_detector.log    # Файл логов (создается автоматически)
└── README.md             # Эта документация
```

## Логирование

Программа ведет подробные логи всех действий в файле `allow_detector.log`. Логи включают:
- Запуск и остановку программы
- Обнаружение кнопок "Allow"
- Выполненные клики
- Ошибки и предупреждения

## Устранение неполадок

### Курсор мыши перемещается
- Отключите опцию "Background clicks" если нужны обычные клики
- Или включите "Background clicks" для работы без перемещения курсора

### VS Code должен быть развернут?
- **НЕТ!** Новая версия работает даже со свернутым VS Code
- Программа захватывает окно в фоне и отправляет клики напрямую

### Кнопки не обнаруживаются
- Попробуйте снизить порог уверенности в настройках
- Убедитесь, что кнопки "Allow" видны на экране
- Проверьте логи для подробной информации

### Высокое использование CPU
- Увеличьте интервал обнаружения в настройках
- Остановите программу, когда она не нужна

## Безопасность

⚠️ **Важно**: Эта программа автоматически нажимает кнопки в VS Code. Используйте её осторожно и только тогда, когда вы уверены в безопасности действий.

## Ограничения

- Работает только с Visual Studio Code
- Поддерживает только Windows  
- ~~Требует видимое окно VS Code~~ **Теперь работает даже со свернутым VS Code!**

## Разработка

Для разработки и отладки:

1. Клонируйте проект
2. Установите зависимости: `pip install -r requirements.txt`
3. Запустите в режиме разработки: `python allow_detector.py`

### Добавление новых шаблонов кнопок

Чтобы улучшить обнаружение, вы можете добавить изображения кнопок в папку `templates/`:
- `allow_button.png` - обычное состояние кнопки Allow
- `allow_button_hover.png` - кнопка Allow при наведении
- `continue_button.png` - обычное состояние кнопки Continue  
- `continue_button_hover.png` - кнопка Continue при наведении

## Лицензия

Этот проект создан для личного использования. Используйте на свой страх и риск.

## Поддержка

Если у вас есть вопросы или проблемы:
1. Проверьте файл логов `allow_detector.log`
2. Убедитесь, что все зависимости установлены корректно
3. Проверьте, что VS Code запущен и видим