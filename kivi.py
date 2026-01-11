from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.camera import Camera
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup
from datetime import datetime

from ultralytics import YOLO
from gtts import gTTS
from playsound import playsound
import pyttsx3
import os

# --------------------------------
# REMEDY DATABASE
# --------------------------------
REMEDIES = {

    "bacterial spot": {
        "status": "Diseased",
        "type": "Bacterial Disease",
        "remedy_en": "Use copper-based bactericide. Avoid overhead irrigation.",
        "remedy_ta": "Copper-based bactericide use pannunga. Mela irundhu thanni thelichal vendam."
    },

    "early blight": {
        "status": "Diseased",
        "type": "Fungal Disease",
        "remedy_en": "Apply chlorothalonil or mancozeb fungicide. Remove infected leaves.",
        "remedy_ta": "Chlorothalonil alladhu mancozeb fungicide use pannunga. Paathippu patta ilaigal remove pannunga."
    },

    "healthy": {
        "status": "Healthy",
        "type": "Healthy Leaf",
        "remedy_en": "No treatment needed. Maintain proper irrigation and nutrition.",
        "remedy_ta": "Maruthuvam thevai illa. Sariyana neer paasana matrum uram kodunga."
    },

    "late blight": {
        "status": "Diseased",
        "type": "Fungal Disease",
        "remedy_en": "Apply mancozeb or metalaxyl fungicide. Destroy infected plants.",
        "remedy_ta": "Mancozeb alladhu metalaxyl fungicide use pannunga. Paathippu patta payirgal azhikka vendum."
    },

    "leaf mold": {
        "status": "Diseased",
        "type": "Fungal Disease",
        "remedy_en": "Improve air circulation. Apply suitable fungicide.",
        "remedy_ta": "Kaathu nalla oodum vagai seiyunga. Sariyana fungicide use pannunga."
    },

    "septoria leaf spot": {
        "status": "Diseased",
        "type": "Fungal Disease",
        "remedy_en": "Remove affected leaves. Apply fungicide regularly.",
        "remedy_ta": "Paathippu patta ilaigal remove pannunga. Thodarndhu fungicide use pannunga."
    },

    "spider mite": {
        "status": "Diseased",
        "type": "Pest Disease",
        "remedy_en": "Spray neem oil or insecticidal soap.",
        "remedy_ta": "Neem oil alladhu insecticidal soap spray pannunga."
    },

    "two-spotted spider mite": {
        "status": "Diseased",
        "type": "Pest Disease",
        "remedy_en": "Increase humidity. Apply recommended miticide.",
        "remedy_ta": "Humidity increase pannunga. Sariyana miticide use pannunga."
    },

    "target spot": {
        "status": "Diseased",
        "type": "Fungal Disease",
        "remedy_en": "Apply appropriate fungicide. Avoid leaf wetness.",
        "remedy_ta": "Sariyana fungicide use pannunga. Ilai nanaiya vidama paarunga."
    },

    "tomato mosaic virus": {
        "status": "Diseased",
        "type": "Viral Disease",
        "remedy_en": "Remove infected plants. Disinfect tools and avoid handling plants when wet.",
        "remedy_ta": "Paathippu patta payirgal remove pannunga. Karuvigal disinfect pannunga. Nananja payirgalai thodadha."
    },

    "tomato yellow leaf curl virus": {
        "status": "Diseased",
        "type": "Viral Disease",
        "remedy_en": "Control whiteflies. Remove infected plants. Use resistant varieties.",
        "remedy_ta": "Whitefly control pannunga. Paathippu patta payirgal remove pannunga. Virus-resistant variety use pannunga."
    }

}
# ============================================
# MAIN APP
# ============================================
class LeafDiseaseApp(App):

    def build(self):
        # Root scrollview for entire app
        scroll_root = ScrollView(size_hint=(1, 1))
        main_layout = GridLayout(cols=1, size_hint_y=None, padding=10, spacing=10)
        main_layout.bind(minimum_height=main_layout.setter('height'))

        # Title
        main_layout.add_widget(Label(text="🌿 Leaf Disease Monitor", font_size="24sp", size_hint_y=None, height=40))

        # Image view
        self.image_view = Image(size_hint_y=None, height=200)
        main_layout.add_widget(self.image_view)

        # Camera
        self.camera = Camera(play=False, resolution=(640, 480), size_hint_y=None, height=300)
        main_layout.add_widget(self.camera)

        btn_cam = Button(text="📷 Open Camera", size_hint_y=None, height=50)
        btn_cam.bind(on_press=self.start_camera)
        main_layout.add_widget(btn_cam)

        btn_cap = Button(text="📸 Capture & Detect", size_hint_y=None, height=50)
        btn_cap.bind(on_press=self.capture_image)
        main_layout.add_widget(btn_cap)

        btn_folder = Button(text="📂 Select Image from Folder", size_hint_y=None, height=50)
        btn_folder.bind(on_press=self.open_folder)
        main_layout.add_widget(btn_folder)

        # Info label
        self.info = Label(text="Select or capture a leaf image", markup=True, halign="left",
                          valign="top", size_hint_y=None)
        self.info.bind(width=lambda *x: self.info.setter("text_size")(self.info, (self.info.width, None)))
        self.info.bind(texture_size=lambda *x: self.info.setter("height")(self.info, self.info.texture_size[1]))
        main_layout.add_widget(self.info)

        # Voice buttons with spacing
        voice_layout = BoxLayout(orientation="vertical", spacing=10, size_hint_y=None, height=120)
        btn_en = Button(text="🔊 English Voice", size_hint_y=None, height=50)
        btn_en.bind(on_press=self.speak_english)
        btn_ta = Button(text="🔊 Tamil Voice", size_hint_y=None, height=50)
        btn_ta.bind(on_press=self.speak_tamil)
        voice_layout.add_widget(btn_en)
        voice_layout.add_widget(btn_ta)
        main_layout.add_widget(voice_layout)

        # History
        main_layout.add_widget(Label(text="History", font_size="18sp", size_hint_y=None, height=30))
        self.history = GridLayout(cols=1, size_hint_y=None, spacing=5)
        self.history.bind(minimum_height=self.history.setter('height'))
        main_layout.add_widget(self.history)

        scroll_root.add_widget(main_layout)

        # Voice engine
        self.engine = pyttsx3.init()
        self.last_data = None

        # YOLO model
        self.model = YOLO("best.pt")  # Replace with your trained model path

        return scroll_root

    # ---------------- CAMERA ----------------
    def start_camera(self, instance):
        self.camera.play = True

    def capture_image(self, instance):
        filename = f"leaf_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        self.camera.export_to_png(filename)
        self.camera.play = False
        self.image_view.source = filename
        self.predict_image(filename)

    # ---------------- FOLDER ----------------
    def open_folder(self, instance):
        chooser = FileChooserIconView(filters=["*.jpg", "*.png", "*.jpeg"])
        popup = Popup(title="Select Leaf Image", content=chooser, size_hint=(0.9, 0.9))
        chooser.bind(on_submit=lambda ch, sel, touch: self.load_image(sel, popup))
        popup.open()

    def load_image(self, selection, popup):
        if selection:
            img = selection[0]
            self.image_view.source = img
            self.predict_image(img)
        popup.dismiss()

    # ---------------- YOLO ----------------
    def predict_image(self, image_path):
        result = self.model.predict(image_path, imgsz=224, verbose=False)
        cls = result[0].probs.top1
        disease = result[0].names[cls]

        data = REMEDIES.get(disease.lower(), REMEDIES["healthy"])
        self.last_data = data

        self.info.text = (
            f"[b]Disease:[/b] {disease}\n"
            f"[b]Status:[/b] {data['status']}\n"
            f"[b]Type:[/b] {data['type']}\n\n"
            f"[b]Remedy:[/b]\n{data['remedy_en']}\n{data['remedy_ta']}"
        )

        self.add_history(image_path, disease, data)

    # ---------------- HISTORY ----------------
    def add_history(self, img, disease, data):
        box = BoxLayout(size_hint_y=None, height=100, spacing=5)
        box.add_widget(Image(source=img, size_hint=(0.3, 1)))
        lbl = Label(text=f"[b]{disease}[/b]\n{data['remedy_en']}\n{data['remedy_ta']}",
                    markup=True, halign="left", valign="top")
        lbl.bind(texture_size=lbl.setter('size'))
        box.add_widget(lbl)
        self.history.add_widget(box)

    # ---------------- VOICE ----------------
    def speak_english(self, instance):
        if self.last_data:
            self.engine.say(self.last_data["remedy_en"])
            self.engine.runAndWait()

    def speak_tamil(self, instance):
        if self.last_data:
            tts = gTTS(self.last_data["remedy_ta"], lang="ta")
            tts.save("ta.mp3")
            playsound("ta.mp3")
            os.remove("ta.mp3")


if __name__ == "__main__":
    LeafDiseaseApp().run()
