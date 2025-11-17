import tkinter as tk
from tkinter import ttk, messagebox
from ui.base_window import BaseWindow
from services.book_service import BookService
from services.loan_service import LoanService
from models.loan import Loan

class AdminWindow(BaseWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.root.title("Admin Dashboard")
        self.root.geometry("1000x700")

        tk.Label(self.root, text="ADMIN DASHBOARD", font=("Times New Roman", 18, "bold")).pack(pady=10)

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)

        self.tab_buku(notebook)
        self.tab_pinjam(notebook)
        self.tab_terlambat(notebook)

        tk.Button(self.root, text="Logout", command=self.logout).pack(pady=5)

    def tab_buku(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Kelola Buku")

        # Form tambah
        form = tk.Frame(frame)
        form.pack(pady=10)
        tk.Label(form, text="Judul:").grid(row=0, column=0)
        self.e_judul = tk.Entry(form, width=30)
        self.e_judul.grid(row=0, column=1, padx=5)

        tk.Label(form, text="Penulis:").grid(row=1, column=0)
        self.e_penulis = tk.Entry(form, width=30)
        self.e_penulis.grid(row=1, column=1, padx=5)

        tk.Label(form, text="ISBN:").grid(row=2, column=0)
        self.e_isbn = tk.Entry(form, width=30)
        self.e_isbn.grid(row=2, column=1, padx=5)

        tk.Label(form, text="Stok:").grid(row=3, column=0)
        self.e_stok = tk.Entry(form, width=10)
        self.e_stok.grid(row=3, column=1, padx=5, sticky="w")

        tk.Button(form, text="Tambah Buku", bg="#2196F3", fg="white",
                  command=self.tambah_buku).grid(row=4, column=1, pady=10, sticky="e")

        # Tabel buku (tanpa ID di display)
        cols = ("ID", "Judul", "Penulis", "ISBN", "Total", "Tersedia")
        display_cols = ("Judul", "Penulis", "ISBN", "Total", "Tersedia")
        
        self.tree_buku = ttk.Treeview(frame, columns=cols, show="headings", displaycolumns=display_cols)
        
        # Set heading dan width untuk kolom yang ditampilkan
        for c in display_cols:
            self.tree_buku.heading(c, text=c)
            if c in ["Judul", "Penulis"]:
                self.tree_buku.column(c, width=180)
            elif c == "ISBN":
                self.tree_buku.column(c, width=120)
            else:
                self.tree_buku.column(c, width=80)
        
        # ID tetap ada tapi disembunyikan (width=0)
        self.tree_buku.column("ID", width=0, stretch=False)
        self.tree_buku.pack(fill="both", expand=True, padx=20, pady=10)
        self.tree_buku.bind("<Double-1>", self.edit_buku)

        self.refresh_buku()

    def tambah_buku(self):
        try:
            judul = self.e_judul.get().strip()
            penulis = self.e_penulis.get().strip()
            isbn = self.e_isbn.get().strip()
            stok = self.e_stok.get().strip()

            # Validasi input
            if not judul or not penulis or not isbn or not stok:
                messagebox.showerror("Error", "Semua field harus diisi!")
                return

            stok_int = int(stok)
            if stok_int < 0:
                messagebox.showerror("Error", "Stok tidak boleh negatif!")
                return

            # Panggil BookService untuk tambah buku
            book = BookService.create_book(
                title=judul,
                author=penulis,
                isbn=isbn,
                total_count=stok_int
            )

            if book:
                messagebox.showinfo("Sukses", f"Buku '{judul}' berhasil ditambahkan!")
                self.clear_form_buku()
                self.refresh_buku()
            else:
                messagebox.showerror("Error", "Gagal menambahkan buku. Cek console untuk detail.")

        except ValueError:
            messagebox.showerror("Error", "Stok harus berupa angka!")
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")

    def refresh_buku(self):
        # Hapus semua item di treeview
        for i in self.tree_buku.get_children():
            self.tree_buku.delete(i)
        
        # Load data dari BookService
        books = BookService.get_all_books()
        for book in books:
            # Cek attribute mana yang ada
            available = getattr(book, 'available_count', None) or getattr(book, 'available', 0)
            
            self.tree_buku.insert("", "end", values=(
                book.id,
                book.title,
                book.author,
                book.isbn,
                book.total_count,
                available
            ))

    def clear_form_buku(self):
        self.e_judul.delete(0, "end")
        self.e_penulis.delete(0, "end")
        self.e_isbn.delete(0, "end")
        self.e_stok.delete(0, "end")

    def edit_buku(self, event):
        try:
            item = self.tree_buku.selection()[0]
            values = self.tree_buku.item(item, "values")
            book_id = values[0]
            current_title = values[1]
            current_author = values[2]
            current_isbn = values[3]
            current_total = values[4]
            current_available = values[5]
            
            # Buat dialog edit
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Edit Buku")
            edit_window.geometry("400x350")
            edit_window.resizable(False, False)
            
            tk.Label(edit_window, text="EDIT BUKU", font=("Arial", 14, "bold")).pack(pady=10)
            
            # Form edit
            form = tk.Frame(edit_window)
            form.pack(pady=10, padx=20)
            
            tk.Label(form, text="Judul:").grid(row=0, column=0, sticky="w", pady=5)
            e_title = tk.Entry(form, width=30)
            e_title.insert(0, current_title)
            e_title.grid(row=0, column=1, pady=5)
            
            tk.Label(form, text="Penulis:").grid(row=1, column=0, sticky="w", pady=5)
            e_author = tk.Entry(form, width=30)
            e_author.insert(0, current_author)
            e_author.grid(row=1, column=1, pady=5)
            
            tk.Label(form, text="ISBN:").grid(row=2, column=0, sticky="w", pady=5)
            e_isbn = tk.Entry(form, width=30)
            e_isbn.insert(0, current_isbn)
            e_isbn.grid(row=2, column=1, pady=5)
            
            tk.Label(form, text="Total Stok:").grid(row=3, column=0, sticky="w", pady=5)
            e_total = tk.Entry(form, width=15)
            e_total.insert(0, current_total)
            e_total.grid(row=3, column=1, pady=5, sticky="w")
            
            tk.Label(form, text="Tersedia:").grid(row=4, column=0, sticky="w", pady=5)
            e_available = tk.Entry(form, width=15)
            e_available.insert(0, current_available)
            e_available.grid(row=4, column=1, pady=5, sticky="w")
            
            # Tombol simpan & hapus
            btn_frame = tk.Frame(edit_window)
            btn_frame.pack(pady=20)
            
            def save_changes():
                try:
                    title = e_title.get().strip()
                    author = e_author.get().strip()
                    isbn = e_isbn.get().strip()
                    total = int(e_total.get().strip())
                    available = int(e_available.get().strip())
                    
                    if not title or not author or not isbn:
                        messagebox.showerror("Error", "Semua field harus diisi!")
                        return
                    
                    if total < 0 or available < 0:
                        messagebox.showerror("Error", "Stok tidak boleh negatif!")
                        return
                    
                    if available > total:
                        messagebox.showerror("Error", "Stok tersedia tidak boleh lebih dari total!")
                        return
                    
                    # Update ke database
                    success = BookService.update_book(
                        book_id=book_id,
                        title=title,
                        author=author,
                        isbn=isbn,
                        total_count=total,
                        available_count=available
                    )
                    
                    if success:
                        messagebox.showinfo("Sukses", "Buku berhasil diupdate!")
                        edit_window.destroy()
                        self.refresh_buku()
                    else:
                        messagebox.showerror("Error", "Gagal update buku. Cek console.")
                
                except ValueError:
                    messagebox.showerror("Error", "Stok harus berupa angka!")
                except Exception as e:
                    messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
            
            def delete_book():
                confirm = messagebox.askyesno(
                    "Konfirmasi Hapus",
                    f"Yakin ingin menghapus buku '{current_title}'?\nData tidak bisa dikembalikan!"
                )
                if confirm:
                    success = BookService.delete_book(book_id)
                    if success:
                        messagebox.showinfo("Sukses", "Buku berhasil dihapus!")
                        edit_window.destroy()
                        self.refresh_buku()
                    else:
                        messagebox.showerror("Error", "Gagal menghapus buku. Cek console.")
            
            tk.Button(btn_frame, text="💾 Simpan", bg="#4CAF50", fg="white", 
                     width=12, command=save_changes).pack(side="left", padx=5)
            tk.Button(btn_frame, text="🗑️ Hapus", bg="#f44336", fg="white", 
                     width=12, command=delete_book).pack(side="left", padx=5)
            tk.Button(btn_frame, text="Batal", width=12, 
                     command=edit_window.destroy).pack(side="left", padx=5)
            
        except IndexError:
            pass

    def tab_pinjam(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Konfirmasi Peminjaman")

        cols = ("ID Loan", "User", "Buku", "Status", "Tenggat")
        self.tree_pinjam = ttk.Treeview(frame, columns=cols, show="headings")
        for c in cols:
            self.tree_pinjam.heading(c, text=c)
            self.tree_pinjam.column(c, width=160)
        self.tree_pinjam.pack(fill="both", expand=True, padx=20, pady=10)
        self.tree_pinjam.bind("<Double-1>", self.konfirmasi_pinjam)

        self.refresh_pinjam()

    def refresh_pinjam(self):
        for i in self.tree_pinjam.get_children():
            self.tree_pinjam.delete(i)
        loans = LoanService().list_all_loans()
        print(loans)
        for l in loans:
            buku = f"{l['books']['title']} - {l['books']['author']}"
            self.tree_pinjam.insert("", "end", values=(l["id"], l["users"]["username"], buku, l["status"], l["due_date"]))

    def konfirmasi_pinjam(self, event):
        try:
            item = self.tree_pinjam.selection()[0]
            loan_id = self.tree_pinjam.item(item, "values")[0]
            status = self.tree_pinjam.item(item, "values")[3]
            if status == "pending":
                Loan.confirm(loan_id)
                messagebox.showinfo("Sukses", "Peminjaman dikonfirmasi!")
                self.refresh_pinjam()
            else:
                messagebox.showinfo("Info", f"Status peminjaman: {status}")
        except IndexError:
            pass

    def tab_terlambat(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Terlambat")

        cols = ("User", "Buku", "Tenggat")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=200)
        tree.pack(fill="both", expand=True, padx=20, pady=10)

        for l in LoanService().mark_overdue():
            tree.insert("", "end", values=(l["users"]["username"], l["books"]["title"], l["due_date"]))

    def logout(self):
        self.root.destroy()
        from ui.login_window import LoginWindow
        LoginWindow().run()