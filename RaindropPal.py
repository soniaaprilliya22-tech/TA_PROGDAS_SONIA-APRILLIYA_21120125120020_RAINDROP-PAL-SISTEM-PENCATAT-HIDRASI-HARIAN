import os, csv
from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox

class User:
    def __init__(self):
        self.berat = 0.0
    
    def hitung_target(self, berat):
        self.berat = max(0.0, float(berat))
        return int(self.berat * 30)

class Log:
    def __init__(self, logfile='data/log.csv'):
        self.logfile = logfile
        os.makedirs(os.path.dirname(logfile), exist_ok=True)
        if not os.path.exists(logfile):
            with open(logfile, 'w', newline='', encoding='utf-8') as f:
                csv.writer(f).writerow(['date', 'time', 'amount_ml'])
    
    def simpan(self, amount):
        now = datetime.now()
        with open(self.logfile, 'a', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow([now.date().isoformat(), now.time().strftime("%H:%M:%S"), amount])
    
    def baca_hari_ini(self):
        hasil = []
        today = date.today().isoformat()
        with open(self.logfile, 'r', encoding='utf-8') as f:
            for row in csv.DictReader(f):
                if row['date'] == today:
                    hasil.append({'time': row['time'], 'amount_ml': int(row['amount_ml'])})
        return hasil
    
    def total_hari_ini(self):
        return sum(e['amount_ml'] for e in self.baca_hari_ini())
    
    def reset_hari_ini(self):
        today = date.today().isoformat()
        temp = self.logfile + '.tmp'
        with open(self.logfile, 'r', encoding='utf-8') as fr, open(temp, 'w', newline='', encoding='utf-8') as fw:
            reader, writer = csv.DictReader(fr), csv.writer(fw)
            writer.writerow(['date', 'time', 'amount_ml'])
            for row in reader:
                if row['date'] != today:
                    writer.writerow([row['date'], row['time'], row['amount_ml']])
        os.replace(temp, self.logfile)

class AppGUI:
    def __init__(self, root):
        self.root = root
        self.user = User()
        self.tracker = Log()
        self.target = 0
        root.title("💧 RainDrop Pal")
        root.geometry("750x600")
        root.configure(bg='#e8f5e9')
        ttk.Style().configure('Horizontal.TProgressbar', background='#66bb6a', troughcolor='#c8e6c9', thickness=20)
        self.build_ui()
        self.refresh()
    
    def build_ui(self):
        hdr = tk.Frame(self.root, bg='#e8f5e9')
        hdr.pack(fill='x', padx=20, pady=15)
        tk.Label(hdr, text="💧 RainDrop Pal", bg='#e8f5e9', fg='#2e7d32', font=('Times New Roman', 20, 'bold')).pack()
        tk.Label(hdr, text="rekam asupan minummu hanya dalam satu klik!", bg='#e8f5e9', fg='#2e7d32', font=('Times New Roman', 12)).pack()
        
        main = tk.Frame(self.root, bg='#e8f5e9')
        main.pack(fill='both', expand=True, padx=20, pady=15)
        

        c1 = tk.Frame(main, bg='white', relief='solid', bd=1)
        c1.pack(fill='x', pady=(0, 10))
        tk.Label(c1, text="⚖️ Masukkan Berat Badan", bg='white', fg='#2e7d32', font=('Times New Roman', 12, 'bold')).pack(anchor='w', padx=15, pady=(15, 5))
        f1 = tk.Frame(c1, bg='white')
        f1.pack(fill='x', padx=15, pady=(0, 15))
        tk.Label(f1, text="Berat (kg):", bg='white', fg='#2e7d32', font=('Times New Roman', 10)).pack(side='left')
        self.entry_berat = tk.Entry(f1, font=('Times New Roman', 10), width=10, relief='solid', bd=1)
        self.entry_berat.pack(side='left', padx=5)
        tk.Button(f1, text="Hitung Target", command=self.hitung, bg='#66bb6a', fg='white', font=('Times New Roman', 10, 'bold'), relief='raised', padx=15, pady=6, cursor='hand2').pack(side='left')
        self.lbl_target = tk.Label(c1, text="Target: - ml", bg='white', fg='#66bb6a', font=('Times New Roman', 12, 'bold'))
        self.lbl_target.pack(anchor='w', padx=15, pady=(0, 15))
        

        c2 = tk.Frame(main, bg='white', relief='solid', bd=1)
        c2.pack(fill='x', pady=(0, 10))
        tk.Label(c2, text="💧 Catat Minumanmu", bg='white', fg='#2e7d32', font=('Times New Roman', 12, 'bold')).pack(anchor='w', padx=15, pady=(15, 5))
        self.lbl_warning = tk.Label(c2, text="⚠️ Silakan hitung target terlebih dahulu", bg='white', fg='#ef5350', font=('Times New Roman', 10, 'italic'))
        self.lbl_warning.pack(padx=15, pady=(0, 10))
        
        f2 = tk.Frame(c2, bg='white')
        f2.pack(fill='x', padx=15, pady=(0, 10))
        tk.Label(f2, text="Jumlah (ml):", bg='white', fg='#2e7d32', font=('Times New Roman', 10)).pack(side='left')
        self.entry_amount = tk.Entry(f2, font=('Times New Roman', 10), width=10, relief='solid', bd=1, state='disabled')
        self.entry_amount.pack(side='left', padx=5)
        self.btn_tambah = tk.Button(f2, text="+ Tambah", command=self.tambah, bg='#66bb6a', fg='white', font=('Times New Roman', 10, 'bold'), relief='raised', padx=15, pady=6, state='disabled', cursor='hand2')
        self.btn_tambah.pack(side='left')
        
        self.progressbar = ttk.Progressbar(c2, length=400, mode='determinate')
        self.progressbar.pack(fill='x', padx=15, pady=(0, 8))
        self.lbl_progress = tk.Label(c2, text="Total: 0 ml (0%)", bg='white', fg='#2e7d32', font=('Times New Roman', 12, 'bold'))
        self.lbl_progress.pack(padx=15, pady=(0, 15))
        

        c3 = tk.Frame(main, bg='white', relief='solid', bd=1)
        c3.pack(fill='both', expand=True)
        h = tk.Frame(c3, bg='white')
        h.pack(fill='x', padx=15, pady=(15, 5))
        tk.Label(h, text="📋 Riwayat Hari Ini", bg='white', fg='#2e7d32', font=('Times New Roman', 12, 'bold')).pack(side='left')
        tk.Button(h, text="🗑️ Reset", command=self.reset, bg="#66bb6a", fg='white', font=('Times New Roman', 10, 'bold'), relief='raised', padx=10, pady=4, cursor='hand2').pack(side='right')
        
        scroll = ttk.Scrollbar(c3)
        scroll.pack(side='right', fill='y', padx=(0, 15), pady=(0, 15))
        self.tree = ttk.Treeview(c3, columns=('time', 'amount'), show='headings', height=8, yscrollcommand=scroll.set)
        self.tree.heading('time', text='⏰ Waktu')
        self.tree.heading('amount', text='💧 Jumlah (ml)')
        self.tree.column('time', width=150, anchor='center')
        self.tree.column('amount', width=150, anchor='center')
        self.tree.pack(side='left', fill='both', expand=True, padx=(15, 0), pady=(0, 15))
        scroll.config(command=self.tree.yview)
        
    
    def hitung(self):
        berat_input = self.entry_berat.get().strip()
        if berat_input == "":
            messagebox.showerror("Error", "Masukkan berat badan!")
            return
        
        cek_angka = berat_input.replace('.', '').replace(',', '').isdigit()
        if cek_angka == False:
            messagebox.showerror("Error", "Masukkan angka yang valid!")
            return
        
        self.target = self.user.hitung_target(berat_input)
        if self.target > 0:
            self.lbl_target.config(text=f"Target: {self.target} ml ✓")
            self.entry_amount.config(state='normal')
            self.btn_tambah.config(state='normal')
            self.lbl_warning.pack_forget()
            self.refresh()
        else:
            messagebox.showerror("Error", "Masukkan angka yang valid!")
            return
    
    def tambah(self):
        amount_input = self.entry_amount.get().strip()
        if amount_input == "":
            messagebox.showerror("Error", "Masukkan jumlah minuman!")
            return
        
        cek_angka = amount_input.replace('.', '').replace(',', '').isdigit()
        if cek_angka == False:
            messagebox.showerror("Error", "Masukkan angka yang valid")
            return
        
        amt = int(float(amount_input))
        if amt > 0:
            self.tracker.simpan(amt)
            self.entry_amount.delete(0, tk.END)
            self.refresh()
            if self.tracker.total_hari_ini() >= self.target:
                messagebox.showinfo("Selamat! 🎉", "Target minum harian tercapai!")
        else:
            messagebox.showerror("Error", "Jumlah harus lebih dari 0!")
    
    def reset(self):
        if messagebox.askyesno("Konfirmasi", "Hapus semua data hari ini?"):
            self.tracker.reset_hari_ini()
            self.refresh()
    
    def refresh(self):
        total = self.tracker.total_hari_ini()
        if self.target > 0:
            pct = (total / self.target) * 100  
            pct = int(pct)                     
            pct = min(100, pct)                
        else:
            pct = 0
        self.progressbar['value'] = pct
        self.lbl_progress.config(text=f"Total: {total} ml ({pct}%)")
        for i in self.tree.get_children(): self.tree.delete(i)
        for e in self.tracker.baca_hari_ini():
            self.tree.insert('', 'end', values=(e['time'], e['amount_ml']))

if __name__ == '__main__':
    root = tk.Tk()
    AppGUI(root)
    root.mainloop()
