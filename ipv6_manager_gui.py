#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
IPv6 Manager GUI
تطبيق رسومي لإدارة إعدادات IPv6 على نظام Linux
يسمح بتعطيل وتفعيل IPv6 بسهولة من خلال واجهة رسومية
"""

import tkinter as tk
from tkinter import messagebox, ttk
import subprocess
import os
import sys
import arabic_reshaper
from bidi.algorithm import get_display


def fix_arabic_text(text):
    """إصلاح عرض النصوص العربية في tkinter"""
    try:
        reshaped_text = arabic_reshaper.reshape(text)
        bidi_text = get_display(reshaped_text)
        return bidi_text
    except Exception:
        return text


class IPv6ManagerGUI:
    """واجهة رسومية لإدارة إعدادات IPv6"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("مدير إعدادات IPv6")
        self.root.geometry("500x350")
        self.root.resizable(False, False)
        
        # تحديد ملف الإعدادات
        self.config_file = "/etc/sysctl.conf"
        self.ipv6_config_lines = [
            "net.ipv6.conf.all.disable_ipv6 = 1",
            "net.ipv6.conf.default.disable_ipv6 = 1",
            "net.ipv6.conf.lo.disable_ipv6 = 1"
        ]
        self.comment_header = "# --- WireGuard: تعطيـل IPv6 دائـم لمنـع التسـرب ---"
        
        # إنشاء الواجهة
        self.setup_ui()
        
        # تحديث الحالة الأولية
        self.update_status()
    
    def setup_ui(self):
        """إنشاء عناصر الواجهة الرسومية"""
        
        # إطار رئيسي
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان التطبيق
        title_label = tk.Label(
            main_frame,
            text=fix_arabic_text("مدير إعدادات IPv6"),
            font=("TkDefaultFont", 16, "bold"),
            fg="#2c3e50"
        )
        title_label.pack(pady=(0, 20))
        
        # إطار الحالة
        status_frame = tk.LabelFrame(
            main_frame,
            text=fix_arabic_text("الحالة الحالية"),
            font=("TkDefaultFont", 11, "bold"),
            padx=15,
            pady=15
        )
        status_frame.pack(fill=tk.X, pady=(0, 20))
        
        # ملصق الحالة
        self.status_label = tk.Label(
            status_frame,
            text=fix_arabic_text("جاري التحقق..."),
            font=("TkDefaultFont", 12, "bold"),
            fg="#34495e"
        )
        self.status_label.pack()
        
        # مؤشر مرئي للحالة
        self.status_indicator = tk.Canvas(
            status_frame,
            width=100,
            height=100,
            bg="white",
            highlightthickness=0
        )
        self.status_indicator.pack(pady=(10, 0))
        
        # إطار الأزرار
        buttons_frame = tk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        # زر التعطيل
        self.disable_button = tk.Button(
            buttons_frame,
            text=fix_arabic_text("تعطيل IPv6"),
            font=("TkDefaultFont", 11, "bold"),
            bg="#e74c3c",
            fg="white",
            activebackground="#c0392b",
            activeforeground="white",
            relief=tk.RAISED,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.disable_ipv6
        )
        self.disable_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        # زر التفعيل
        self.enable_button = tk.Button(
            buttons_frame,
            text=fix_arabic_text("تفعيل IPv6"),
            font=("TkDefaultFont", 11, "bold"),
            bg="#27ae60",
            fg="white",
            activebackground="#229954",
            activeforeground="white",
            relief=tk.RAISED,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.enable_ipv6
        )
        self.enable_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # زر التحديث
        refresh_button = tk.Button(
            buttons_frame,
            text=fix_arabic_text("تحديث الحالة"),
            font=("TkDefaultFont", 10),
            bg="#3498db",
            fg="white",
            activebackground="#2980b9",
            activeforeground="white",
            relief=tk.RAISED,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.update_status
        )
        refresh_button.pack(pady=(15, 0))
        
        # معلومات إضافية
        info_label = tk.Label(
            main_frame,
            text=fix_arabic_text("يتطلب صلاحيات المسؤول (sudo)"),
            font=("TkDefaultFont", 9, "italic"),
            fg="#7f8c8d"
        )
        info_label.pack(side=tk.BOTTOM, pady=(10, 0))
    
    def draw_status_indicator(self, is_disabled):
        """رسم مؤشر مرئي للحالة"""
        self.status_indicator.delete("all")
        
        if is_disabled:
            # IPv6 معطل - دائرة حمراء
            color = "#e74c3c"
            text = fix_arabic_text("معطل")
        else:
            # IPv6 مفعل - دائرة خضراء
            color = "#27ae60"
            text = fix_arabic_text("مفعل")
        
        # رسم دائرة
        self.status_indicator.create_oval(
            10, 10, 90, 90,
            fill=color,
            outline="#34495e",
            width=2
        )
        
        # إضافة نص بسيط
        self.status_indicator.create_text(
            50, 50,
            text=text,
            font=("TkDefaultFont", 10, "bold"),
            fill="white"
        )
    
    def check_ipv6_status(self):
        """التحقق من حالة IPv6 الحالية"""
        try:
            result = subprocess.run(
                ["sysctl", "-n", "net.ipv6.conf.all.disable_ipv6"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                value = result.stdout.strip()
                return value == "1"  # True إذا كان معطلاً
            else:
                return False
        except Exception as e:
            print(f"خطأ في التحقق من الحالة: {e}")
            return False
    
    def update_status(self):
        """تحديث عرض الحالة"""
        is_disabled = self.check_ipv6_status()
        
        if is_disabled:
            self.status_label.config(
                text=fix_arabic_text("IPv6 معطل"),
                fg="#27ae60"
            )
            self.disable_button.config(state=tk.DISABLED)
            self.enable_button.config(state=tk.NORMAL)
        else:
            self.status_label.config(
                text=fix_arabic_text("IPv6 مفعل"),
                fg="#e74c3c"
            )
            self.disable_button.config(state=tk.NORMAL)
            self.enable_button.config(state=tk.DISABLED)
        
        # تحديث المؤشر المرئي
        self.draw_status_indicator(is_disabled)
    
    def disable_ipv6(self):
        """تعطيل IPv6"""
        # طلب تأكيد المستخدم
        confirm = messagebox.askyesno(
            fix_arabic_text("تأكيد"),
            fix_arabic_text("هل تريد تعطيل IPv6 على النظام؟\n") +
            fix_arabic_text("سيتم تعديل ملف /etc/sysctl.conf")
        )
        
        if not confirm:
            return
        
        try:
            # التحقق من وجود الإعدادات مسبقاً
            check_cmd = f"grep -Fxq '{self.ipv6_config_lines[0]}' {self.config_file}"
            result = subprocess.run(
                ["sudo", "bash", "-c", check_cmd],
                capture_output=True,
                timeout=10
            )
            
            if result.returncode == 0:
                # الإعدادات موجودة مسبقاً، نطبقها فقط
                subprocess.run(
                    ["sudo", "sysctl", "-p"],
                    capture_output=True,
                    timeout=10,
                    check=True
                )
            else:
                # إضافة الإعدادات إلى الملف
                commands = [
                    f"echo '' >> {self.config_file}",
                    f"echo '{self.comment_header}' >> {self.config_file}"
                ]
                
                for line in self.ipv6_config_lines:
                    commands.append(f"echo '{line}' >> {self.config_file}")
                
                # تنفيذ الأوامر
                for cmd in commands:
                    subprocess.run(
                        ["sudo", "bash", "-c", cmd],
                        capture_output=True,
                        timeout=10,
                        check=True
                    )
                
                # تطبيق التغييرات
                subprocess.run(
                    ["sudo", "sysctl", "-p"],
                    capture_output=True,
                    timeout=10,
                    check=True
                )
            
            # تحديث الحالة
            self.update_status()
            
            # عرض رسالة نجاح
            messagebox.showinfo(
                fix_arabic_text("نجح"),
                fix_arabic_text("تم تعطيل IPv6 بنجاح!\n") +
                fix_arabic_text("التغييرات دائمة وستبقى بعد إعادة التشغيل.")
            )
            
        except subprocess.TimeoutExpired:
            messagebox.showerror(
                fix_arabic_text("خطأ"),
                fix_arabic_text("انتهت مهلة العملية.\n") +
                fix_arabic_text("يرجى المحاولة مرة أخرى.")
            )
        except subprocess.CalledProcessError as e:
            messagebox.showerror(
                fix_arabic_text("خطأ"),
                fix_arabic_text(f"فشل تعطيل IPv6.\n") +
                fix_arabic_text(f"تأكد من تشغيل التطبيق بصلاحيات sudo.\n\n") +
                fix_arabic_text(f"الخطأ: {e}")
            )
        except Exception as e:
            messagebox.showerror(
                fix_arabic_text("خطأ"),
                fix_arabic_text(f"حدث خطأ غير متوقع:\n{str(e)}")
            )
    
    def enable_ipv6(self):
        """تفعيل IPv6"""
        # طلب تأكيد المستخدم
        confirm = messagebox.askyesno(
            fix_arabic_text("تأكيد"),
            fix_arabic_text("هل تريد تفعيل IPv6 على النظام؟\n") +
            fix_arabic_text("سيتم تعديل ملف /etc/sysctl.conf")
        )
        
        if not confirm:
            return
        
        try:
            # حذف أسطر التعطيل من الملف
            sed_commands = []
            
            # تجهيز السلاسل النصية بشكل منفصل لتجنب مشاكل f-string
            escaped_header = self.comment_header.replace('/', '\\/').replace('[', '\\[').replace(']', '\\]')
            
            # حذف العنوان
            sed_commands.append(f"sed -i '/{escaped_header}/d' {self.config_file}")
            
            # حذف أسطر الإعدادات
            for line in self.ipv6_config_lines:
                escaped_line = line.replace('/', '\\/').replace('.', '\\.').replace('[', '\\[').replace(']', '\\]')
                sed_commands.append(f"sed -i '/{escaped_line}/d' {self.config_file}")
            
            # تنفيذ الأوامر
            for cmd in sed_commands:
                subprocess.run(
                    ["sudo", "bash", "-c", cmd],
                    capture_output=True,
                    timeout=10,
                    check=True
                )
            
            # تطبيق التغييرات لتفعيل IPv6
            enable_commands = [
                "sudo sysctl -w net.ipv6.conf.all.disable_ipv6=0",
                "sudo sysctl -w net.ipv6.conf.default.disable_ipv6=0",
                "sudo sysctl -w net.ipv6.conf.lo.disable_ipv6=0"
            ]
            
            for cmd in enable_commands:
                subprocess.run(
                    cmd.split(),
                    capture_output=True,
                    timeout=10,
                    check=True
                )
            
            # تحديث الحالة
            self.update_status()
            
            # عرض رسالة نجاح
            messagebox.showinfo(
                fix_arabic_text("نجح"),
                fix_arabic_text("تم تفعيل IPv6 بنجاح!\n") +
                fix_arabic_text("التغييرات دائمة وستبقى بعد إعادة التشغيل.")
            )
            
        except subprocess.TimeoutExpired:
            messagebox.showerror(
                fix_arabic_text("خطأ"),
                fix_arabic_text("انتهت مهلة العملية.\n") +
                fix_arabic_text("يرجى المحاولة مرة أخرى.")
            )
        except subprocess.CalledProcessError as e:
            messagebox.showerror(
                fix_arabic_text("خطأ"),
                fix_arabic_text(f"فشل تفعيل IPv6.\n") +
                fix_arabic_text(f"تأكد من تشغيل التطبيق بصلاحيات sudo.\n\n") +
                fix_arabic_text(f"الخطأ: {e}")
            )
        except Exception as e:
            messagebox.showerror(
                fix_arabic_text("خطأ"),
                fix_arabic_text(f"حدث خطأ غير متوقع:\n{str(e)}")
            )


def main():
    """دالة رئيسية لتشغيل التطبيق"""
    # التحقق من نظام التشغيل
    if sys.platform != "linux":
        print("تنبيه: هذا التطبيق يعمل على أنظمة Linux فقط.")
        sys.exit(1)
    
    # إنشاء النافذة الرئيسية
    root = tk.Tk()
    app = IPv6ManagerGUI(root)
    
    # تشغيل التطبيق
    root.mainloop()


if __name__ == "__main__":
    main()
