
# Living ASCII Portrait

An interactive, animated ASCII portrait created using HTML, CSS, JavaScript, and the HTML Canvas API.

This project transforms a portrait into thousands of ASCII characters, bringing it to life through realistic animations, cinematic camera movements, and interactive cursor effects.

## ✨ Features

- **ASCII Portrait Rendering** – Creates a detailed portrait using a dynamic ASCII character ramp.
- **Animated Portrait Reveal** – Characters fall from top to bottom to gradually construct the portrait.
- **Cinematic Zoom** – Smooth camera transition from the full portrait to a close-up of the face.
- **Realistic Eye Animation** – Natural blinking, subtle eye movements, and cursor-based gaze tracking.
- **Flowing Hair Animation** – Hair strands move naturally with a simulated breeze.
- **Interactive Cursor Effects** – ASCII characters react to cursor movement with smooth displacement.
- **Ripple Effects** – Expanding ASCII ripples appear when interacting with the canvas.
- **Breathing Animation** – Subtle movements create a living portrait effect.
- **Silver Glow & Shimmer** – Monochrome highlights add depth and visual detail.
- **Responsive Design** – Automatically adapts to different screen sizes.

## 🛠️ Tech Stack

- HTML5
- CSS3
- JavaScript (Vanilla JS)
- HTML Canvas API
- Python
- Pillow
- NumPy

## 📂 Project Structure

```text
living-ascii-portrait/
│
├── index.html
├── styles.css
├── portrait-data.js
├── wallpaper.js
├── build_portrait_data.py
└── README.md
```

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

### 2. Navigate to the Project Directory

```bash
cd living-ascii-portrait
```

### 3. Run the Project

Start a local development server:

```bash
python3 -m http.server 8000
```

Open your browser and visit:

```text
http://localhost:8000
```

**Note:** Keep all project files in the same directory. The `portrait-data.js` file must load before `wallpaper.js`.

## 🐍 Regenerating Portrait Data (Optional)

The Python script generates the ASCII portrait data from a source image.

Install the required dependencies:

```bash
pip install Pillow numpy
```

Update the image and output paths inside `build_portrait_data.py`, then execute:

```bash
python3 build_portrait_data.py
```

This generates the `portrait-data.js` file used by the animation.

## ⚙️ Customization

You can customize the project by modifying:

- **ASCII Density:** Change the character ramp and grid dimensions in `build_portrait_data.py`.
- **Animation:** Adjust animation timing and movement in `wallpaper.js`.
- **Appearance:** Modify background and canvas styling in `styles.css`.
- **Portrait:** Use another source image and regenerate the portrait data.

## 💡 How It Works

1. A source portrait is processed using Python, Pillow, and NumPy.
2. Image brightness is converted into different ASCII characters.
3. Facial features and other regions are identified and stored as structured data.
4. JavaScript renders the ASCII characters using HTML Canvas.
5. Multiple animation systems bring the portrait to life through blinking, hair movement, breathing, cursor interaction, and cinematic zoom.

## 🌟 Highlights

This project explores the creative possibilities of generative art and interactive animation, turning a static portrait into a dynamic digital experience using nothing but code.

## 📜 License

No license has been specified yet.
