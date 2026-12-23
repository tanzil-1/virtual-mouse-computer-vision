
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import datetime
import logging

import cv2
from PIL import Image, ImageTk, ImageGrab

from src.app_controller import VirtualMouseController
from src.database import get_session_history
from src.config import (
    APP_NAME,
    APP_VERSION,
    SCREENSHOT_DIR,
    DATA_DIR
)


# --------------------------------------------------
# 1. LOGGING CONFIGURATION
# --------------------------------------------------

DATA_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=DATA_DIR / "app.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# 2. MAIN GUI CLASS
# --------------------------------------------------

class VirtualMouseGUI:

    def __init__(self, root):

        self.root = root

        self.root.title(APP_NAME)
        self.root.geometry("1120x760")
        self.root.minsize(950, 680)

        self.root.configure(bg="#101827")

        self.app = VirtualMouseController()

        self.is_tracking = False
        self.after_id = None
        self.camera_image = None

        self._configure_style()
        self._build_interface()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

    # --------------------------------------------------
    # 3. VISUAL STYLE
    # --------------------------------------------------

    def _configure_style(self):

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "TNotebook",
            background="#101827",
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            background="#253449",
            foreground="#CBD5E1",
            padding=(18, 10),
            font=("Segoe UI", 10, "bold")
        )

        style.map(
            "TNotebook.Tab",
            background=[("selected", "#087F72")],
            foreground=[("selected", "white")]
        )

        style.configure(
            "Treeview",
            background="#172538",
            foreground="#E2E8F0",
            fieldbackground="#172538",
            rowheight=30,
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background="#253449",
            foreground="white",
            font=("Segoe UI", 9, "bold")
        )

    # --------------------------------------------------
    # 4. BUILD MAIN INTERFACE
    # --------------------------------------------------

    def _build_interface(self):

        header = tk.Frame(
            self.root,
            bg="#101827",
            padx=24,
            pady=18
        )

        header.pack(fill="x")

        tk.Label(
            header,
            text="VIRTUAL MOUSE",
            font=("Segoe UI", 22, "bold"),
            fg="#55D6D0",
            bg="#101827"
        ).pack(side="left")

        tk.Label(
            header,
            text="Computer Vision Control System",
            font=("Segoe UI", 10),
            fg="#94A3B8",
            bg="#101827"
        ).pack(side="left", padx=16, pady=8)

        self.header_status = tk.Label(
            header,
            text="READY",
            font=("Segoe UI", 10, "bold"),
            fg="#55D6D0",
            bg="#172538",
            padx=14,
            pady=7
        )

        self.header_status.pack(side="right")

        # Main notebook
        self.notebook = ttk.Notebook(self.root)

        self.notebook.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.dashboard_tab = tk.Frame(
            self.notebook,
            bg="#101827"
        )

        self.settings_tab = tk.Frame(
            self.notebook,
            bg="#101827"
        )

        self.history_tab = tk.Frame(
            self.notebook,
            bg="#101827"
        )

        self.notebook.add(
            self.dashboard_tab,
            text="Dashboard"
        )

        self.notebook.add(
            self.settings_tab,
            text="Settings"
        )

        self.notebook.add(
            self.history_tab,
            text="Session History"
        )

        self._build_dashboard()
        self._build_settings()
        self._build_history()

        # Bottom status bar
        self.footer = tk.Label(
            self.root,
            text=f"{APP_NAME} | Version {APP_VERSION}",
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#172538",
            anchor="w",
            padx=18,
            pady=9
        )

        self.footer.pack(fill="x", side="bottom")

    # --------------------------------------------------
    # 5. DASHBOARD
    # --------------------------------------------------

    def _build_dashboard(self):

        container = tk.Frame(
            self.dashboard_tab,
            bg="#101827",
            padx=10,
            pady=10
        )

        container.pack(fill="both", expand=True)

        # Camera section
        camera_panel = tk.Frame(
            container,
            bg="#172538",
            padx=12,
            pady=12
        )

        camera_panel.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        tk.Label(
            camera_panel,
            text="CAMERA PREVIEW",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg="#172538"
        ).pack(anchor="w", pady=(0, 10))

        self.camera_label = tk.Label(
            camera_panel,
            text="Camera is not running",
            font=("Segoe UI", 14),
            fg="#94A3B8",
            bg="#080E18",
            width=60,
            height=22
        )

        self.camera_label.pack(
            fill="both",
            expand=True
        )

        # Control section
        control_panel = tk.Frame(
            container,
            bg="#172538",
            padx=18,
            pady=18,
            width=270
        )

        control_panel.pack(
            side="right",
            fill="y"
        )

        control_panel.pack_propagate(False)

        tk.Label(
            control_panel,
            text="MOUSE CONTROL",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg="#172538"
        ).pack(anchor="w", pady=(0, 20))

        tk.Label(
            control_panel,
            text="TRACKING STATUS",
            font=("Segoe UI", 9, "bold"),
            fg="#94A3B8",
            bg="#172538"
        ).pack(anchor="w")

        self.tracking_status = tk.Label(
            control_panel,
            text="Inactive",
            font=("Segoe UI", 13, "bold"),
            fg="#F59E0B",
            bg="#172538"
        )

        self.tracking_status.pack(anchor="w", pady=(5, 20))

        tk.Label(
            control_panel,
            text="TOTAL CLICKS",
            font=("Segoe UI", 9, "bold"),
            fg="#94A3B8",
            bg="#172538"
        ).pack(anchor="w")

        self.click_label = tk.Label(
            control_panel,
            text="0",
            font=("Segoe UI", 30, "bold"),
            fg="#55D6D0",
            bg="#172538"
        )

        self.click_label.pack(anchor="w", pady=(5, 25))

        self.start_button = tk.Button(
            control_panel,
            text="START TRACKING",
            command=self.start_tracking,
            font=("Segoe UI", 10, "bold"),
            bg="#087F72",
            fg="white",
            activebackground="#06665C",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            pady=12
        )

        self.start_button.pack(fill="x", pady=5)

        self.stop_button = tk.Button(
            control_panel,
            text="STOP TRACKING",
            command=self.stop_tracking,
            font=("Segoe UI", 10, "bold"),
            bg="#963E49",
            fg="white",
            activebackground="#75303A",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            pady=12,
            state="disabled"
        )

        self.stop_button.pack(fill="x", pady=5)

        tk.Button(
            control_panel,
            text="SAVE SCREENSHOT",
            command=self.save_screenshot,
            font=("Segoe UI", 10, "bold"),
            bg="#253449",
            fg="white",
            activebackground="#344A63",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            pady=12
        ).pack(fill="x", pady=(25, 5))

        tk.Label(
            control_panel,
            text="GESTURE GUIDE",
            font=("Segoe UI", 10, "bold"),
            fg="#55D6D0",
            bg="#172538"
        ).pack(anchor="w", pady=(25, 8))

        tk.Label(
            control_panel,
            text="Move index finger:\nMove cursor\n\nPinch thumb + index:\nLeft click",
            font=("Segoe UI", 9),
            fg="#CBD5E1",
            bg="#172538",
            justify="left"
        ).pack(anchor="w")

    # --------------------------------------------------
    # 6. SETTINGS TAB
    # --------------------------------------------------

    def _build_settings(self):

        panel = tk.Frame(
            self.settings_tab,
            bg="#172538",
            padx=30,
            pady=25
        )

        panel.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        tk.Label(
            panel,
            text="APPLICATION SETTINGS",
            font=("Segoe UI", 15, "bold"),
            fg="white",
            bg="#172538"
        ).pack(anchor="w", pady=(0, 25))

        settings = self.app.get_settings()

        self.sensitivity_value = tk.DoubleVar(
            value=settings["cursor_sensitivity"]
        )

        self.smoothing_value = tk.DoubleVar(
            value=settings["smoothing_alpha"]
        )

        self.pinch_value = tk.DoubleVar(
            value=settings["pinch_threshold"]
        )

        self._add_setting(
            panel,
            "Cursor Sensitivity",
            self.sensitivity_value,
            0.5,
            2.0,
            0.1
        )

        self._add_setting(
            panel,
            "Cursor Smoothing",
            self.smoothing_value,
            0.01,
            1.0,
            0.01
        )

        self._add_setting(
            panel,
            "Pinch Threshold",
            self.pinch_value,
            0.01,
            0.20,
            0.01
        )

        tk.Button(
            panel,
            text="SAVE SETTINGS",
            command=self.save_settings,
            font=("Segoe UI", 10, "bold"),
            bg="#087F72",
            fg="white",
            relief="flat",
            padx=20,
            pady=12,
            cursor="hand2"
        ).pack(anchor="w", pady=25)

    def _add_setting(
        self,
        parent,
        label,
        variable,
        minimum,
        maximum,
        resolution
    ):

        section = tk.Frame(
            parent,
            bg="#172538"
        )

        section.pack(fill="x", pady=12)

        tk.Label(
            section,
            text=label,
            font=("Segoe UI", 10, "bold"),
            fg="#E2E8F0",
            bg="#172538"
        ).pack(anchor="w")

        tk.Scale(
            section,
            variable=variable,
            from_=minimum,
            to=maximum,
            resolution=resolution,
            orient="horizontal",
            length=450,
            bg="#172538",
            fg="white",
            troughcolor="#087F72",
            highlightthickness=0
        ).pack(anchor="w")

    def save_settings(self):

        try:

            self.app.update_settings(
                cursor_sensitivity=self.sensitivity_value.get(),
                smoothing_alpha=self.smoothing_value.get(),
                pinch_threshold=self.pinch_value.get()
            )

            messagebox.showinfo(
                "Settings Saved",
                "Your settings have been saved successfully."
            )

        except Exception as error:

            logging.exception("Could not save settings.")

            messagebox.showerror(
                "Settings Error",
                f"Could not save settings:\n{error}"
            )

    # --------------------------------------------------
    # 7. SESSION HISTORY TAB
    # --------------------------------------------------

    def _build_history(self):

        panel = tk.Frame(
            self.history_tab,
            bg="#172538",
            padx=15,
            pady=15
        )

        panel.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        tk.Label(
            panel,
            text="SESSION HISTORY",
            font=("Segoe UI", 15, "bold"),
            fg="white",
            bg="#172538"
        ).pack(anchor="w", pady=(0, 15))

        columns = (
            "ID",
            "Start Time",
            "End Time",
            "Duration",
            "Clicks"
        )

        self.history_table = ttk.Treeview(
            panel,
            columns=columns,
            show="headings"
        )

        for column in columns:

            self.history_table.heading(
                column,
                text=column
            )

            self.history_table.column(
                column,
                width=150,
                anchor="center"
            )

        self.history_table.pack(
            fill="both",
            expand=True
        )

        tk.Button(
            panel,
            text="REFRESH HISTORY",
            command=self.refresh_history,
            bg="#087F72",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15,
            pady=10
        ).pack(anchor="w", pady=15)

        self.refresh_history()

    def refresh_history(self):

        try:

            for item in self.history_table.get_children():

                self.history_table.delete(item)

            sessions = get_session_history()

            for session in sessions:

                session_id, start, end, duration, clicks = session

                self.history_table.insert(
                    "",
                    "end",
                    values=(
                        session_id,
                        start,
                        end or "Incomplete",
                        f"{duration:.2f} sec",
                        clicks
                    )
                )

        except Exception as error:

            logging.exception("Could not load session history.")

            messagebox.showerror(
                "History Error",
                f"Could not load session history:\n{error}"
            )

    # --------------------------------------------------
    # 8. START TRACKING
    # --------------------------------------------------

    def start_tracking(self):

        if self.is_tracking:
            return

        try:

            self.app.start()

            self.is_tracking = True

            self.start_button.config(state="disabled")
            self.stop_button.config(state="normal")

            self.tracking_status.config(
                text="Starting...",
                fg="#F59E0B"
            )

            self.header_status.config(
                text="STARTING",
                fg="#F59E0B"
            )

            self.update_camera()

        except Exception as error:

            logging.exception("Could not start tracking.")

            messagebox.showerror(
                "Startup Error",
                f"Could not start virtual mouse:\n{error}"
            )

            self._restore_stopped_state()

    # --------------------------------------------------
    # 9. UPDATE CAMERA PREVIEW
    # --------------------------------------------------

    def update_camera(self):

        if not self.is_tracking:
            return

        try:

            frame, status = self.app.process_latest_frame()

            error = self.app.get_error()

            if error:

                self._handle_tracking_error(error)
                return

            if frame is not None:

                frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                image = Image.fromarray(frame)

                image = image.resize((640, 480))

                self.camera_image = ImageTk.PhotoImage(image)

                self.camera_label.config(
                    image=self.camera_image,
                    text=""
                )

                self.click_label.config(
                    text=str(self.app.get_total_clicks())
                )

                if status == "Tracking Active":

                    self.tracking_status.config(
                        text="Hand Detected",
                        fg="#55D6D0"
                    )

                    self.header_status.config(
                        text="ACTIVE",
                        fg="#55D6D0"
                    )

                elif status == "Left Click Gesture":

                    self.tracking_status.config(
                        text="Left Click",
                        fg="#55D6D0"
                    )

                elif status == "No Hand Detected":

                    self.tracking_status.config(
                        text="No Hand Detected",
                        fg="#F59E0B"
                    )

                else:

                    self.tracking_status.config(
                        text=status,
                        fg="#F59E0B"
                    )

            # Schedule the next frame update
            self.after_id = self.root.after(
                15,
                self.update_camera
            )

        except Exception as error:

            self._handle_tracking_error(str(error))

    # --------------------------------------------------
    # 10. TRACKING ERROR HANDLING
    # --------------------------------------------------

    def _handle_tracking_error(self, error):

        logging.error(
            "Tracking failed: %s",
            error
        )

        self.stop_tracking(show_message=False)

        messagebox.showerror(
            "Tracking Error",
            f"Virtual mouse stopped:\n{error}"
        )

    # --------------------------------------------------
    # 11. STOP TRACKING
    # --------------------------------------------------

    def stop_tracking(self, show_message=True):

        try:

            self.is_tracking = False

            if self.after_id is not None:

                self.root.after_cancel(self.after_id)
                self.after_id = None

            self.app.stop()

            self.refresh_history()

            self._restore_stopped_state()

            if show_message:

                messagebox.showinfo(
                    "Tracking Stopped",
                    "Virtual mouse has stopped successfully."
                )

        except Exception as error:

            logging.exception("Could not stop tracking cleanly.")

            self._restore_stopped_state()

            messagebox.showerror(
                "Shutdown Error",
                f"An error occurred while stopping:\n{error}"
            )

    def _restore_stopped_state(self):

        self.is_tracking = False

        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")

        self.tracking_status.config(
            text="Inactive",
            fg="#F59E0B"
        )

        self.header_status.config(
            text="READY",
            fg="#55D6D0"
        )

        self.camera_label.config(
            image="",
            text="Camera is not running"
        )

        self.camera_image = None

    # --------------------------------------------------
    # 12. SAVE SCREENSHOT
    # --------------------------------------------------

    def save_screenshot(self):

        try:

            self.root.update_idletasks()

            SCREENSHOT_DIR.mkdir(
                parents=True,
                exist_ok=True
            )

            x = self.root.winfo_rootx()
            y = self.root.winfo_rooty()

            width = self.root.winfo_width()
            height = self.root.winfo_height()

            screenshot = ImageGrab.grab(
                bbox=(
                    x,
                    y,
                    x + width,
                    y + height
                )
            )

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            file_path = (
                SCREENSHOT_DIR
                / f"virtual_mouse_{timestamp}.png"
            )

            screenshot.save(file_path)

            messagebox.showinfo(
                "Screenshot Saved",
                f"Screenshot saved successfully:\n{file_path}"
            )

        except Exception as error:

            logging.exception("Screenshot capture failed.")

            messagebox.showerror(
                "Screenshot Error",
                f"Could not save screenshot:\n{error}"
            )

    # --------------------------------------------------
    # 13. CLOSE APPLICATION
    # --------------------------------------------------

    def close_application(self):

        if self.is_tracking:

            confirm = messagebox.askyesno(
                "Exit Application",
                "Tracking is active. Stop tracking and exit?"
            )

            if not confirm:
                return

        try:

            if self.is_tracking:
                self.stop_tracking(show_message=False)

            self.root.destroy()

        except Exception as error:

            logging.exception("Application shutdown failed.")

            messagebox.showerror(
                "Shutdown Error",
                str(error)
            )

            self.root.destroy()


# --------------------------------------------------
# 14. APPLICATION ENTRY POINT
# --------------------------------------------------

def launch_application():

    root = tk.Tk()

    try:

        VirtualMouseGUI(root)

        root.mainloop()

    except Exception as error:

        logging.exception("Application startup failed.")

        messagebox.showerror(
            "Application Error",
            f"Could not launch application:\n{error}"
        )

        root.destroy()
