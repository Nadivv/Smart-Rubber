import psycopg2  
from psycopg2 import Error,  sql
import os as os #untuk menghubungkan vscode sama postgre

def connect_db(): #memulai koneksi
    try:
        connection = psycopg2.connect(
            user="postgres",
            password="191206",
            host="127.0.0.1",
            port="5432",
            database="PROJEK AKHIR"
        )
        cursor = connection.cursor() #menjalankan perintah sql
        cursor.execute("SELECT version();")
        cursor.fetchone() #ambil hasil perintah sql tadi
        return connection, cursor #mengembalikan objek koneksi & kursor
    except (Exception, Error): #jika terjadi kesalahan saat koneksi
        return None, None #Mengembalikan nilai kosong untuk koneksi dan kursor.

def commit_db(connection, cursor): #menyimpan dan menutup koneksi.
    connection.commit() #nyimpan permanen semua perubahan
    affected = cursor.rowcount #hitung berapa banyak baris yang terpengaruh
    cursor.close() #menutup kursor
    connection.close() #menutup koneksi
    return affected #mengembalikan jumlah baris yang terpengaruh

def clear_terminal(): #membersihkan terminal
    os.system('cls' if os.name == 'nt' else 'clear')

import psycopg2

def register(): #mendaftarkan data baru
    while True: # while True digunakan untuk membuat menu berjalan terus-menerus
        clear_terminal() #Membersihkan layar terminal sebelum menampilkan isian register.
        print(r"""
███                █    ███     █   █           
█   █████ ███ ███ ███   █ █ █ █ ███ ███ ███ ███ 
 █  █ █ █   █ █    █    ██  █ █ █ █ █ █ ███ █   
  █ █ █ █ ███ █    █    █ █ █ █ █ █ █ █ █   █   
███ █ █ █ ███ █    ██   █ █ ███ ███ ███ ███ █
        """)
        print("=== REGISTER AKUN SMARTRUBBER ===")
        print("\nIngin Mendaftar Sebagai apa?")
        print("1. Admin")
        print("2. Petani")
        print("3. Pengepul")
        print("==================================")
        print("4. Login")
        print("5. Keluar")

        pilihan = input("Pilih role atau menu lain (1/2/3/4/5): ") #meminta input dari user

        if pilihan == '4': #jika user milih 4 berarti login ke akun yg sudah ada
            login()
            return #selesai di fungsi ini
        elif pilihan == '5': #pilihan kondisi lain jika 5 berarti logout
            return #selesai disini, kembali ke menu
        elif pilihan in ['1', '2', '3']:
            pass # lanjut ke berikutnya
        else:
            continue # mengulang dari awal karena ada while True
        
        role = {
            '1': 1,   # admin
            '2': 2,   # petani
            '3': 3    # pengepul
        }

        id_role = role[pilihan]

        try:
            connection, cursor = connect_db() #mulai koneksi lagi dengan sql
            if connection is None:
                print("Gagal koneksi database")
                input("Enter")
                continue

            print("\n=== FORM PENDAFTARAN ===") #input daftar
            nama = input("Masukkan Username : ")
            password = input("Masukkan Password : ")
            alamat = input("Masukkan Alamat   : ")
            no_hp = input("Masukkan No HP    : ")

            query = """
                INSERT INTO "user"(nama_user, password_user, alamat, no_hp, id_role)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id_user;
            """

            #Menyimpan perintah SQL untuk INSERT data user baru.

            cursor.execute(query, (nama, password, alamat, no_hp, id_role)) #menjalankan perintah dgn data yg dimasukkan user
            new_id = cursor.fetchone()[0] #mengambil id baru
            connection.commit() #menyimpan permanen data user

            print("\nAkun berhasil dibuat!")
            print("ID User :", new_id)
            print("Role    :", pilihan)
        
            login() #memanggil fungsi login seletah regisnya sukses
            return

        except Exception as e:
            print("Terjadi error:", e)

        finally: #kode ini tetap berjalan maupun berhasil/gagal 
            try:
                cursor.close() # menutup cursor setelah selesai query
                connection.close() # menutup koneksi database agar tidak boros resource
            except:
                pass #digunakan agar program tetap lanjut tanpa error jika data belum dibuat

def logout(role, id_user):
    clear_terminal()
    memastikan = input("Apakah anda yakin untuk Logout (iya/tidak)?: ")

    if memastikan.lower() == "iya":
        register() #kembali ke menu utama
        return
    else: #jika user menjawab tidak berarti kembali ke menu sesuai role
        if role == "admin":
            menu_admin(id_user)
        elif role == "petani":
            menu_petani(id_user)
        elif role == "pengepul":
            menu_pengepul(id_user)


def menu_admin(id_user): #jika admin, masuk ke menu admin
    connection, cursor = connect_db()
    if connection is None:
        return

    while True: #looping menu sampai admin memilih logout
        clear_terminal()
        print("===== MENU ADMIN =====")
        print("1. Lihat Harga Karet")
        print("2. Lihat Semua Stok Karet")
        print("3. Lihat Semua Riwayat Transaksi")
        print("4. Lihat Semua Data Karet")
        print("5. Update Proses Transaksi")
        print("6. Logout")
        print("=====================")

        pilih = input("Pilih Menu (1-6): ")

        # 1. Lihat Harga Karet
        if pilih == '1': #admin pilih menu 1
            clear_terminal() # bersihkan terminalnya
            print("=== HARGA KARET ===")

            try: #jalankan perintah sql untuk mengambil data berikut
                cursor.execute("""
                SELECT
                    k.id_karet,
                    k.jumlah_stok AS stok_tersedia,
                    k.harga_perkilo,
                    k.tanggal_input,
                    q.kategori_kualitas AS kualitas
                FROM karet k
                LEFT JOIN kualitas_karet q 
                    ON k.id_kualitas_karet = q.id_kualitas_karet
                ORDER BY k.id_karet;
                """)
                data = cursor.fetchall() #ambil hasil dari database

                if not data: # jika tidak ada data
                    print("Data karet belum ada.")
                else: #jika ada data
                    for n in data:
                        print("-----------------------------")
                        print(f"ID Karet      : {n[0]}")
                        print(f"Stok          : {n[1]} Kg")
                        print(f"Harga/Kg      : Rp {n[2]:,}")
                        print(f"Tanggal Input : {n[3]}")
                        print(f"Kualitas      : {n[4]}")
                        print("-----------------------------")

            except Exception as e: #jika error
                print("Terjadi kesalahan:", e)

            input("\nTekan enter untuk kembali") #admin harus tekan enter, lalu kembali ke menu

        # 2. Lihat stok karet
        elif pilih == '2': #admin pilih menu 2
            clear_terminal() #bersihkan terminalnya
            print("=== STOK KARET ===")

            try: #jalankan perintah sql untuk mengambil data karet
                cursor.execute("""
                SELECT
                    k.id_karet,
                    k.jumlah_stok AS stok_tersedia,
                    k.tanggal_input,
                    q.kategori_kualitas AS kualitas,
                    k.id_user
                FROM karet k
                LEFT JOIN kualitas_karet q
                    ON k.id_kualitas_karet = q.id_kualitas_karet
                ORDER BY k.id_karet;
                """)
                data = cursor.fetchall() #ambil semua hasil dari data

                if not data: #jika datanya kosong
                    print("Tidak ada stok karet.")
                else: #jika ada datanya
                    for n in data:
                        print("-----------------------------")
                        print(f"ID Karet    : {n[0]}")
                        print(f"Stok        : {n[1]} Kg")
                        print(f"Tanggal     : {n[2]}")
                        print(f"Kualitas    : {n[3]}")
                        print(f"ID Petani   : {n[4]}")
                        print("-----------------------------")

            except Exception as e: #jika error
                print("Terjadi kesalahan:", e)

            input("\nTekan enter untuk kembali") #admin harus tekan enter lalu kembali ke menu

        # 3. Lihat riwayat transaksi
        elif pilih == '3': #jika admin pilih menu 3
            clear_terminal() #bersihkan dulu terminalnya
            print("=== RIWAYAT TRANSAKSI ===")

            try: #jalankan kode sql untuk mengambil data yg menggabungkan banyak tabel
                cursor.execute("""
                SELECT
                    t.id_transaksi,
                    t.tanggal_transaksi,
                    t.total_pembayaran,
                    kr.id_keranjang,
                    kr.jumlah_kg,
                    k.id_karet,
                    k.jumlah_stok,
                    k.harga_perkilo,
                    k.tanggal_input,
                    u_petani.id_user AS id_petani,
                    u_petani.nama_user AS nama_petani,
                    u_petani.no_hp AS no_hp_petani,
                    u_petani.alamat AS alamat_petani,
                    u_pengepul.id_user AS id_pengepul,
                    u_pengepul.nama_user AS nama_pengepul,
                    u_pengepul.no_hp AS no_hp_pengepul,
                    u_pengepul.alamat AS alamat_pengepul
                FROM transaksi t
                LEFT JOIN keranjang kr 
                    ON t.id_transaksi = kr.id_pesanan
                LEFT JOIN karet k 
                    ON kr.id_karet = k.id_karet
                LEFT JOIN "user" u_petani
                    ON k.id_user = u_petani.id_user
                LEFT JOIN pesanan ps
                    ON ps.id_pesanan = t.id_transaksi
                LEFT JOIN "user" u_pengepul
                    ON ps.id_user = u_pengepul.id_user
                WHERE kr.id_keranjang IS NOT NULL
                ORDER BY t.id_transaksi;
                """)
                data = cursor.fetchall() #ambil semua data riwayat transaksi

                if not data: #jika datanya kosong
                    print("Belum ada transaksi.")
                else: #jika datanya ada
                    for d in data:
                        print("-----------------------------")
                        print(f"ID Transaksi  : {d[0]}")
                        print(f"Tanggal       : {d[1]}")
                        print(f"Total Bayar   : Rp {d[2]:,}" if d[2] is not None else "Total Bayar   : -")
                        print(f"ID Keranjang  : {d[3]}")
                        print(f"Jumlah (Kg)   : {d[4]}")
                        print(f"ID Karet      : {d[5]}")
                        print(f"Stok Saat Itu : {d[6]}")
                        print(f"Harga/Kg      : Rp {d[7]:,}")
                        print(f"Tgl Input     : {d[8]}")
                        print(f"Petani        : {d[10]} (ID {d[9]})")
                        print(f"No HP Petani  : {d[11]}")
                        print(f"Alamat Petani : {d[12]}")
                        print(f"Pengepul      : {d[14]} (ID {d[13]})")
                        print(f"No HP         : {d[15]}")
                        print(f"Alamat        : {d[16]}")
                        print("-----------------------------")

            except Exception as e: #jika error
                print("Terjadi kesalahan:", e)

            input("\nTekan enter untuk kembali") #admin harus tekan enter lalu kembali ke menu

        # 4. Lihat seluruh data karet
        elif pilih == '4': #jika admin pilih menu 4
            clear_terminal() #bersihkan dulu terminalnya
            print("=== DATA KARET ===")

            try: #jalankan perintah sql untuk mengambil data jadwal penjemputan
                cursor.execute("""
                SELECT 
                    j.id_jadwal_penjemputan,
                    j.tanggal_penjemputan,
                    j.lokasi_penjemputan,
                    j.id_user as id_petani,
                    pt.nama_user as nama_petani,
                    s.nama_status AS status_penjemputan
                FROM jadwal_penjemputan j
                LEFT JOIN "user" pt
                    ON j.id_user = pt.id_user
                LEFT JOIN status_penjemputan s
                    ON j.id_status_penjemputan = s.id_status_penjemputan
                ORDER BY j.id_jadwal_penjemputan;
                """)
                data = cursor.fetchall() #ambil semua data jadwal penjemputan

                if not data: #jika datanya tidak ada
                    print("Data karet kosong.")
                else: #jika datanya ada
                    for d in data:
                        print("-----------------------------")
                        print(f"ID Jadwal     : {d[0]}")
                        print(f"Tanggal       : {d[1]}")
                        print(f"Lokasi        : {d[2]}")
                        print(f"ID Petani     : {d[3]}")
                        print(f"Nama Petani   : {d[4]}")
                        print(f"Status        : {d[5]}")
                        print("-----------------------------")

            except Exception as e: #jika error
                print("Terjadi kesalahan:", e)

            input("\nTekan enter untuk kembali") #admin harus tekan enter lalu kembali ke menu

       # 5. Update status transaksi
        elif pilih == '5': #jika admin pilih menu 5
            clear_terminal() #bersihkan dulu terminalnya
            print("=== UPDATE STATUS TRANSAKSI ===")

            try:
                id_user_target = input("Masukkan ID Petani: ")
                print("\nPilih Status Baru:")
                print("1. Menunggu Konfirmasi")
                print("2. Dijemput")
                print("3. Diproses")
                print("4. Selesai")
                print("5. Dibatalkan")

                status_baru = input("Pilih Status (1-5): ")

                cursor.execute("""
                    UPDATE jadwal_penjemputan
                    SET id_status_penjemputan = %s
                    WHERE id_user = %s
                """, (status_baru, id_user_target))

                if cursor.rowcount == 0:
                    print("\nID User tidak ditemukan atau tidak punya jadwal penjemputan.")
                else:
                    connection.commit()
                    print("\nStatus penjemputan berhasil diperbarui!")

                    print("\n=== DATA TERBARU JADWAL PENJEMPUTAN ===")
                    cursor.execute("""
                       SELECT 
                            j.id_jadwal_penjemputan,
                            j.tanggal_penjemputan,
                            j.lokasi_penjemputan,
                            j.id_user as id_petani,
                            pt.nama_user as nama_petani,
                            s.nama_status AS status_penjemputan
                        FROM jadwal_penjemputan j
                        LEFT JOIN "user" pt
                            ON j.id_user = pt.id_user
                        LEFT JOIN status_penjemputan s
                            ON j.id_status_penjemputan = s.id_status_penjemputan
                        ORDER BY j.id_jadwal_penjemputan;
                    """, (id_user_target,))
                    
                    hasil = cursor.fetchall()
                    if hasil:
                        for row in hasil:
                            print("-----------------------------")
                            print(f"ID Jadwal            : {row[0]}")
                            print(f"Tanggal Penjemputan  : {row[1]}")
                            print(f"Lokasi Penjemputan   : {row[2]}")
                            print(f"ID Petani            : {row[3]}")
                            print(f"Nama Petani          : {row[4]}")
                            print(f"Status Penjemputan   : {row[5]}")
                            print("-----------------------------")

                    else:
                        print("Tidak ada data jadwal penjemputan ditemukan.")

            except Exception as e:
                print("Terjadi kesalahan:", e)
                connection.rollback()

            input("\nTekan enter untuk kembali")

        # 6. Keluar
        elif pilih == '6': #admin pilih menu 6
            print("Keluar dari menu admin")
            cursor.close() #tutup kursor database
            connection.close() #tutup koneksi ke database
            logout("admin", id_user) #memanggil fungsi logout untuk proses keluar
            return #keluar dari menu admin

        else: #jika selain menu 1-6, kembali ke menu
            menu_admin(id_user)

def menu_petani(id_user): #masuk ke menu petani
    connection, cursor = connect_db() #membuat koneksi dengan sql
    if connection is None: #jika koneksi gagal 
        return #keluar dari fungsi

    while True: #menu akan terus tampil sampai petani memilih menu 6
        clear_terminal() #bersihkan terminal
        print("===== MENU PETANI=====")
        print("1. Update Harga Karet")
        print("2. Update Stok Karet")
        print("3. Proses Transaksi")
        print("4. Jadwal Penjempuntan")
        print("5. Riwayat Transaksi")
        print("6. Logout")
        print("=====================")

        pilih = input("Pilih Menu (1-6): ") #input dari petani untuk masuk menu

# 1. Update Harga karet
        if pilih == '1': #jika petani memilih menu 1
            clear_terminal() #bersihkan terminalnya
            print("=== UPDATE HARGA KARET ===")

            try: #ambil ID, Stok, Harga, dan Tanggal untuk semua karet punya Petani yg sedang login. 
                cursor.execute("""
                   SELECT 
                    id_user as id_petani,
                    jumlah_stok,
                    harga_perkilo,
                    tanggal_input
                FROM karet
                WHERE id_user = %s
                ORDER BY id_karet;
                """, (id_user,))
                daftar = cursor.fetchall() #ambil semua data

                if not daftar: #jika tidak ada data
                    print("Anda belum memiliki data karet.")
                    input("\nTekan enter untuk kembali") #enter untuk kembali ke menu
                    continue #kembali ke menu petani

                print("\nDaftar Karet Anda:") #menampilan data setiap karet
                for d in daftar:
                    print("----------------------------")
                    print(f"ID Petani     : {d[0]}")
                    print(f"Jumlah Stok   : {d[1]} KG")
                    print(f"Harga/Kg      : Rp {d[2]:,}")
                    print(f"Tanggal Input : {d[3]}")
                    print("----------------------------")

                id_karet_target = input("\nMasukkan ID Karet yang ingin diperbarui: ") #input id karet yg mau diubah
                harga_baru = int(input("Masukkan harga baru per kilo (Rp): ")) #input harga baru perkilonya

                #Jalankan perintah SQL untuk mengubah harga dan id karet petani yg dituju
                cursor.execute("""
                    UPDATE karet
                    SET harga_perkilo = %s
                    WHERE id_karet = %s
                    AND id_user = %s
                """, (harga_baru, id_karet_target, id_user))

                connection.commit() #menyimpan perubahan permanen data
                print("\nHarga karet berhasil diperbarui!")

            except Exception as e: #jika error
                print("Terjadi kesalahan:", e)
                connection.rollback() #batalkan perubahannya

            input("\nTekan enter untuk kembali") #enter lalu kembali ke menu petani

            clear_terminal() #bersihkan terminalnya 

            #masuk ke tampilan harga terbaru
            print("=== MELIHAT UPDATE HARGA KARET ===")

            try: #ambil lagi data karet punya petani yg login
                cursor.execute("""
                SELECT 
                id_user as id_petani,
                jumlah_stok,
                harga_perkilo,
                tanggal_input
                    FROM karet
                    WHERE id_user = %s
                    ORDER BY id_karet;
                """, (id_user,))
                daftar = cursor.fetchall() #ambil semua hasil data terbaru

                if not daftar: #jika data kosong
                    print("Anda belum memiliki data karet.")
                    input("\nTekan enter untuk kembali") #enter lalu kembali ke menu petani
                    continue #jeda untuk kembali ke menu utama
                
                #tampilan jika datanya ada
                print("\nDaftar Karet Anda:")
                for d in daftar:
                    print("----------------------------")
                    print(f"ID Petani     : {d[0]}")
                    print(f"Jumlah Stok   : {d[1]} KG")
                    print(f"Harga/Kg      : Rp {d[2]:,}")
                    print(f"Tanggal Input : {d[3]}")
                    print("----------------------------")

            except Exception as e: #jika error
                print("Terjadi kesalahan:", e)
                connection.rollback() #batalkan perubahannya

            input("\nTekan enter untuk kembali") #enter lalu kembali ke menu petani

# 2. Update stok karet
        elif pilih == '2': #jika petani memilih menu 2
            clear_terminal() #bersihkan terminalnya
            print("=== UPDATE STOK KARET ===")

            try: #ambil data karet petani yg sedang login, gabung dgn data kualitas
                cursor.execute("""
                 SELECT 
                    k.id_karet,
                    kk.id_kualitas_karet,
                    k.jumlah_stok,
                    k.harga_perkilo,
                    k.tanggal_input
                FROM karet k
                LEFT JOIN kualitas_karet kk
                ON k.id_kualitas_karet = kk.id_kualitas_karet
                WHERE k.id_user = %s
                ORDER BY k.id_karet;
                """, (id_user,))
                daftar = cursor.fetchall() #ambil semua hasil data karet

                if not daftar: #jika tidak ada
                    print("Anda belum memiliki data karet.")
                    input("\nTekan enter untuk kembali") #enter lalu kembali ke menu petani
                    continue #jeda untuk kembali ke menu utama

                #tampilan untuk detail karet daat ini
                print("\nDaftar Karet Anda:")
                for d in daftar:
                    print("----------------------------")
                    print(f"ID Karet   : {d[0]}")
                    print(f"Kualitas   : {d[1]}")
                    print(f"Stok       : {d[2]} KG")
                    print(f"Harga/Kg   : Rp {d[3]:,}")
                    print("----------------------------")

                id_karet_target = input("\nMasukkan ID Karet yang ingin diupdate stoknya: ") #input id karet yg stoknya mau diubah
                stok_baru = int(input("Masukkan stok baru (KG): ")) #input jumlah stok terbaru

                #Jalankan perintah SQL UPDATE untuk mengubah stok dan id karet yg dituju
                cursor.execute("""
                    UPDATE karet
                    SET jumlah_stok = %s
                    WHERE id_karet = %s
                    AND id_user = %s
                """, (stok_baru, id_karet_target, id_user))

                connection.commit() #menyimpan permanen perubahan
                print("\nStok karet berhasil diperbarui!")

            except Exception as e: #jika error
                print("Terjadi kesalahan:", e)
                connection.rollback() #perubahan tidak disimpan

            input("\nTekan enter untuk kembali") #enter lalu kembali ke menu

            clear_terminal() #bersihkan terminalnya, lalu menampilkan update stok karet jika berhasil
            print("=== MELIHAT UPDATE STOK KARET ===")

            try: #mengambil data karet yg digabungkan dengan kualitas
                cursor.execute("""
                 SELECT 
                    k.id_karet,
                    kk.id_kualitas_karet,
                    k.jumlah_stok,
                    k.harga_perkilo,
                    k.tanggal_input
                FROM karet k
                LEFT JOIN kualitas_karet kk
                ON k.id_kualitas_karet = kk.id_kualitas_karet
                WHERE k.id_user = %s
                ORDER BY k.id_karet;
                       """, (id_user,))
                daftar = cursor.fetchall() #ambil semua data terbaru

                if not daftar: #jika tidak ada data (kosong)
                    print("Anda belum memiliki data karet.")
                    input("\nTekan enter untuk kembali") #tekan enter lalu kembali ke menu
                    continue #jeda, kembali ke menu

                print("\nDaftar Karet Anda (Terupdate):")
                for d in daftar: #menampilkan detail karet terbaru
                    print("----------------------------")
                    print(f"ID Karet   : {d[0]}")
                    print(f"Kualitas   : {d[1]}")
                    print(f"Stok       : {d[2]} KG")
                    print(f"Harga/Kg   : Rp {d[3]:,}")
                    print("----------------------------")

            except Exception as e: #jika terjadi error
                print("Terjadi kesalahan:", e)
                connection.rollback() #membatalkan perubahan

            input("\nTekan enter untuk kembali") #petani harus tekan enter lalu kembali ke menu

        # 3. Proses Transaksi
        elif pilih == '3':   # untuk menampilkan daftar transaksi dari pengepul 
            clear_terminal() 
            print("=== DAFTAR TRANSAKSI ===")

            try: # cursor.execute untuk mengambil data di postgresql dan SELECT untuk menampilkan data nya
                cursor.execute("""
                    SELECT
                        t.id_transaksi,
                        t.tanggal_transaksi,
                        kr.jumlah_kg AS jumlah_diambil,
                        k.harga_perkilo
                    FROM transaksi t
                    JOIN keranjang kr ON t.id_keranjang = kr.id_keranjang
                    JOIN karet k ON kr.id_karet = k.id_karet
                    JOIN "user" p ON k.id_user = p.id_user
                    LEFT JOIN pesanan ps ON ps.id_pesanan = t.id_transaksi
                    WHERE p.id_user = %s
                    ORDER BY t.tanggal_transaksi DESC;
                """, (id_user,)) # mengambil id_user untuk memasukkan placeholder (%s)

                data = cursor.fetchall() # ambil semua data terbaru
                                         # mengambil semua list
                if not data:
                    print("Belum ada transaksi.")
                else:
                    for d in data: # print tampilan per atributnya di SELECT tadi
                        print("----------------------------")
                        print(f"ID Transaksi     : {d[0]}")
                        print(f"Tanggal          : {d[1]}")
                        print(f"Jumlah Diambil   : {d[2]} KG")
                        print(f"Harga per Kilo   : Rp {d[3]:,}")
                        print("----------------------------")

                input("\nTekan enter untuk kembali") #kembali ke menu setelah selesai

            except Exception as e:
                print("Terjadi kesalahan:", e)
                input("\nTekan enter untuk kembali") #kembali ke menu ketika ada error

        # 4. Jadwal penjemputan
        elif pilih == '4':
            clear_terminal()
            print("=== JADWAL PENJEMPUTAN ===")

            try: # menampilan data
                cursor.execute(""" 
                    SELECT
                        j.id_jadwal_penjemputan,
                        j.tanggal_penjemputan,
                        j.lokasi_penjemputan,
                        s.nama_status AS status_penjemputan,
                        pt.nama_user AS nama_petani,
                        pt.no_hp AS kontak_petani
                    FROM jadwal_penjemputan j
                    LEFT JOIN status_penjemputan s
                        ON j.id_status_penjemputan = s.id_status_penjemputan
                    LEFT JOIN "user" pt 
                        ON j.id_user = pt.id_user 
                    WHERE pt.id_user = %s
                    ORDER BY j.tanggal_penjemputan;
                """, (id_user,)) #id_user untuk memasukkan ke placeholder (%s)

                data = cursor.fetchall() # mengambil data terbaru

                if not data: # print jika tidak ada jadwal penjemputan
                    print("Belum ada jadwal penjemputan.")
                else:
                    for d in data: # tampilan dari cursor.execute SELECT tadi
                        print("----------------------------")
                        print(f"ID Jadwal     : {d[0]}")
                        print(f"Tanggal       : {d[1]}")
                        print(f"Lokasi        : {d[2]}")
                        print(f"Status        : {d[3]}")
                        print(f"Petani        : {d[4]}")
                        print(f"Kontak        : {d[5]}")
                        print("----------------------------")

                input("\nTekan enter untuk kembali") #kembali ke menu jika sudah selesai

            except Exception as error:
                print("Terjadi kesalahan:", error)
                input("\nTekan enter untuk kembali") #terjadi error lalu enter untuk balik lagi

        # Riwayat Transaksi
        elif pilih == '5':
            clear_terminal()
            print("=== RIWAYAT TRANSAKSI PETANI ===")

            try: #menampilkan data melalui SELECT 
                cursor.execute("""
                    SELECT
                        t.id_transaksi,
                        t.tanggal_transaksi,
                        t.total_pembayaran,
                        k.id_karet,
                        k.jumlah_stok AS jumlah_kg,
                        k.harga_perkilo,
                        (k.jumlah_stok * k.harga_perkilo) AS total_harga
                    FROM transaksi t
                    LEFT JOIN keranjang kr
                        ON t.id_keranjang = kr.id_keranjang
                    LEFT JOIN karet k
                        ON kr.id_karet = k.id_karet
                    LEFT JOIN pesanan ps
                        ON ps.id_pesanan = t.id_transaksi
                    WHERE k.id_user = %s
                    ORDER BY t.tanggal_transaksi DESC;
                """, (id_user,))

                data = cursor.fetchall() #mengambil data terbaru melalui semua baris query

                if not data:
                    print("Belum ada transaksi.") # jika data tidak ada
                else:
                    for d in data:
                        print("----------------------------")
                        print(f"ID Transaksi : {d[0]}")
                        print(f"Tanggal      : {d[1]}")
                        print(f"Total Bayar  : Rp {d[2]:,}")
                        print(f"ID Karet     : {d[3]}")
                        print(f"Jumlah (Kg)  : {d[4]}")
                        print(f"Harga/Kg     : Rp {d[5]:,}")
                        print(f"Total Harga  : Rp {d[6]:,}")
                        print("----------------------------")

                input("\nTekan enter untuk kembali") # enter untuk selesai dan kembali ke menu

            except Exception as error:
                print("Terjadi kesalahan:", error)
                input("\nTekan enter untuk kembali") #kembali ke menu jika terjadi error

        # 6. Keluar
        elif pilih == '6':
            print("Keluar dari menu petani")
            cursor.close()
            connection.close()
            logout("petani", id_user)
            return #keluar dari menu dan beralih ke fungsi logout(), memastikan apakah bener untuk mau keluar
    
        else: #jika memilih selain angka 1-6 akan mengulang/kembali ke menu
            menu_petani(id_user)

def menu_pengepul(id_user): #masuk ke menu pengepul
    connection, cursor = connect_db() #membuat connect ke sql
    if connection is None: #jika koneksi gagal 
        return#

    while True:
        clear_terminal() #megnhapus terminal terlebih dahulu lalu menampilkan menu
        print("===== MENU PENGEPUL =====")
        print("1. Lihat Harga Karet")
        print("2. Pesan Karet")
        print("3. Update Jadwal Penjemputan")
        print("4. Lihat Riwayat Transaksi")
        print("5. Lihat Proses Transaksi")
        print("6. Logout")
        print("=====================")

        pilih = input("Pilih Menu (1-6): ") #memilih menu

        # 1. Lihat harga karet
        if pilih == '1':
            clear_terminal()
            print("=== DAFTAR HARGA KARET ===")

            try: #menampilkanmdata melalui SELECT
                cursor.execute("""
                SELECT 
                    k.id_karet,
                    k.jumlah_stok,
                    k.harga_perkilo,
                    pt.nama_user AS diinput_oleh
                FROM karet k
                JOIN "user" pt ON k.id_user = pt.id_user
                ORDER BY k.id_karet ASC;
                """)

                data = cursor.fetchall() #menampilkan data melalui semua baris

                if not data:
                    print("Data karet kosong.") #jika data sedang kosong
                else:
                    for d in data: #tampilan data nya
                        print("----------------------------")
                        print(f"ID Karet     : {d[0]}")
                        print(f"Jumlah_stok  : {d[1]}")
                        print(f"Harga/Kg     : Rp {d[2]:,}/kg")
                        print(f"Diinput Oleh : {d[3]}")
                        print("----------------------------")

            except Exception as error:
                print("Terjadi kesalahan:", error)

            input("\nTekan enter untuk kembali") #terjadi kesalahan lalu enter untuk kembali

        # 2. Pesan karet
        elif pilih == '2':
            clear_terminal()
            print("=== PESAN KARET ===")

            try: #tampilan data melalui SELECT
                cursor.execute("""
                    SELECT 
                        k.id_karet, 
                        kk.kategori_kualitas, 
                        k.harga_perkilo, 
                        k.jumlah_stok
                    FROM karet k
                    JOIN kualitas_karet kk ON k.id_kualitas_karet = kk.id_kualitas_karet
                    ORDER BY k.id_karet;
                """)

                daftar = cursor.fetchall() #menampilkan data di tiap barisnya

                if not daftar: #jika tidak ada data
                    print("Belum ada stok karet.")
                    input("\nTekan enter untuk kembali")

                print("\n--- DAFTAR KARET TERSEDIA ---") # tampilaat data daftar karet
                for d in daftar:
                    print(f"ID {d[0]} | Kualitas: {d[1]} | Harga: Rp {d[2]:,} | Stok: {d[3]} Kg")

                # masukkan inputan data, bebas sesuai maunya user
                id_karet = input("\nMasukkan ID Karet yang ingin dibeli: ")
                jumlah_kg = int(input("Masukkan jumlah (Kg): "))

                #menampilkan melalui SELECT
                cursor.execute("""
                    SELECT harga_perkilo, jumlah_stok 
                    FROM karet
                    WHERE id_karet = %s;
                """, (id_karet,)) #mengambil id_karet untuk dimasukkan ke placeholder (%s)

                k = cursor.fetchone() #menampilkan data terbaru melalui tiap baris

                if not k: # tidak ada id yang sesuai
                    print("ID karet tidak ditemukan.")
                    input("\nTekan enter unutk kembali")

                harga, stok = k

                if jumlah_kg > stok: #jumlah inputan melebihi jumlah stok dari data
                    print("Stok tidak mencukupi!")
                    input("\nTekan enter untuk kembali")

                total = jumlah_kg * harga # jumlah perkilo dikali harga untuk total

                # untuk update/mengubah data
                cursor.execute("""
                    UPDATE karet
                    SET jumlah_stok = jumlah_stok - %s
                    WHERE id_karet = %s;
                """, (jumlah_kg, id_karet))

                # INSERT INTO untuk menambah data
                cursor.execute("""
                INSERT INTO keranjang (jumlah_kg, id_kualitas_karet, id_karet, id_pesanan)
                VALUES (%s,
                    (SELECT id_kualitas_karet FROM karet WHERE id_karet = %s),
                    %s,
                    DEFAULT)
                RETURNING id_keranjang;
                """, (jumlah_kg, id_karet)) #memasukkan ke placeholder

                id_keranjang = cursor.fetchone()[0] #Mengambil satu baris hasil query dari database,
                                                    #hasil berupa tuple

                connection.commit() #mengkonekkan lagi

                print("\nPesanan berhasil dibuat!")
                print(f"Total bayar: Rp {total:,}") #menampilkan variabel total yang sudah di operasikan

                #menampilkan data
                cursor.execute("""
                    SELECT
                        id_keranjang,
                        jumlah_kg,
                        id_kualitas_karet,
                        id_karet,
                        id_pesanan
                    FROM keranjang
                    WHERE id_keranjang = %s;
                """, (id_keranjang,))

                data_keranjang = cursor.fetchone() #mengambil 1 baris

                print("\n=== DATA KERANJANG ===") # tampilan data  
                print(f"ID Keranjang      : {data_keranjang[0]}")
                print(f"Jumlah            : {data_keranjang[1]} Kg")
                print(f"ID Kualitas       : {data_keranjang[2]}")
                print(f"ID Karet          : {data_keranjang[3]}")
                print(f"ID Pesanan        : {data_keranjang[4]}")

            except Exception as e:
                print("Terjadi kesalahan:", e)
                connection.rollback() #undo semua perubahan yang belum disimpan

            input("\nTekan enter untuk kembali") #kembali ke menu

        # 3. Update jadwal penjemputan
        elif pilih == '3':
            clear_terminal()
            print("=== UPDATE JADWAL PENJEMPUTAN ===")

            # inputan untuk mengupdate
            id_jadwal = input("Masukkan ID Jadwal Penjemputan: ")
            tanggal_baru = input("Tanggal baru (YYYY-MM-DD): ")
            lokasi_baru = input("Lokasi baru: ")
            status_baru = input("ID Status baru: ")

            try: #mengubah databse dengan UPDATE
                cursor.execute("""
                UPDATE jadwal_penjemputan
                SET 
                    tanggal_penjemputan = %s,
                    lokasi_penjemputan = %s,
                    id_status_penjemputan = %s
                WHERE id_jadwal_penjemputan = %s;
                """, (tanggal_baru, lokasi_baru, status_baru, id_jadwal)) #memasukkan ke placeholder

                connection.commit()# mengconnect an kembali
                print("\nJadwal berhasil diperbarui!")

                #menampilkan data dengan SELECT
                cursor.execute("""
                SELECT
                    id_jadwal_penjemputan,
                    tanggal_penjemputan,
                    lokasi_penjemputan,
                    id_status_penjemputan,
                    id_user 
                FROM jadwal_penjemputan
                WHERE id_jadwal_penjemputan = %s;
                """, (id_jadwal,))

                data = cursor.fetchone() #mengambil data berupa baris(tuple)

                print("\n=== DATA SETELAH UPDATE ===")
                print(f"ID Jadwal           : {data[0]}")
                print(f"Tanggal Penjemputan : {data[1]}")
                print(f"Lokasi Penjemputan  : {data[2]}")
                print(f"ID Status           : {data[3]}")
                print(f"ID User             : {data[4]}")

            except Exception as e:
                print("Terjadi kesalahan:", e)
                connection.rollback() #undo perubahan yang belum tersimpan jika error

            input("\nTekan enter untuk kembali")

        # 4. Riwayat Transaksi
        elif pilih == '4':
            clear_terminal()
            print("=== LIHAT RIWAYAT TRANSAKSI ===")
            #input id_pengepul
            id_user = input("Masukkan ID pengepul: ")

            try: #menampilkan data melalui SELECT
                cursor.execute("""
                    SELECT
                        ps.id_pesanan,
                        ps.tanggal_pesanan,
                        pg.nama_user AS nama_pengepul,
                        pt.nama_user AS nama_petani,
                        k.id_karet,
                        kr.jumlah_kg
                    FROM pesanan ps
                    JOIN "user" pg
                        ON ps.id_user = pg.id_user
                    LEFT JOIN keranjang kr
                        ON kr.id_pesanan = ps.id_pesanan
                    LEFT JOIN karet k
                        ON kr.id_karet = k.id_karet
                    LEFT JOIN "user" pt
                        ON k.id_user = pt.id_user
                    WHERE
                        pg.id_user = %s
                    ORDER BY
                        ps.tanggal_pesanan DESC;
                """, (id_user,)) #ambil placeholder dari id_user

                data = cursor.fetchall() #mengambil data melalui baris atau tuple

                if not data: #muncul jika tidak ada data transaksi
                    print("Belum ada transaksi.")
                else: 
                    for t in data:
                        print("----------------------------")
                        print(f"ID Pesanan   : {t[0]}")
                        print(f"Tanggal      : {t[1]}")
                        print(f"Pengepul     : {t[2]}")
                        print(f"Petani       : {t[3]}")
                        print(f"ID Karet     : {t[4]}")
                        print(f"Jumlah (Kg)  : {t[5]}")
                    print("----------------------------")

            except Exception as e:
                print("Terjadi kesalahan:", e)
                connection.rollback() #undo perubahan yang belum tersimpan

            input("\nTekan enter untuk kembali")

        # 5. lihat proses transaksi
        elif pilih == '5':
            clear_terminal() #membersihkan terminal setelah masuk ke menu ini
            print("=== LIHAT PROSES TRANSAKSI ===")

            id_user = input("Masukkan ID petani: ") #input id petani
            
            try: #menampilkan data melalui SELECT
                cursor.execute("""
                SELECT
                    t.id_transaksi, t.tanggal_transaksi, t.total_pembayaran, k.id_karet,
                    k.jumlah_stok AS jumlah_kg,
                    k.harga_perkilo,
                    (k.jumlah_stok * k.harga_perkilo) AS total_harga
                FROM transaksi t
                LEFT JOIN keranjang kr
                    ON t.id_keranjang = kr.id_keranjang
                LEFT JOIN karet k
                    ON kr.id_karet = k.id_karet
                LEFT JOIN pesanan ps
                    ON ps.id_pesanan = t.id_transaksi
                WHERE k.id_user = %s
                ORDER BY t.tanggal_transaksi DESC;
                """, (id_user,)) #%s untuk variabel

                data = cursor.fetchall()
                if not data:
                    print("Belum ada transaksi.") #jika tidak ada transaksi
                else:
                    for d in data: #tampilan data sesuai dengan sql nya
                        print("----------------------------")
                        print(f"ID Transaksi : {d[0]}")
                        print(f"Tanggal      : {d[1]}")
                        print(f"Total Bayar  : Rp {d[2]:,}")
                        print(f"ID Karet     : {d[3]}")
                        print(f"Jumlah (Kg)  : {d[4]} KG")
                        print(f"Harga/Kg     : Rp {d[5]:,}")
                        print(f"Total Harga  : Rp {d[6]:,}")
                        print("----------------------------")

            except Exception as e:
                print("Terjadi kesalahan:", e)
                connection.rollback() #undo perubahan 

            input("\nTekan enter untuk kembali")

        # 6. keluar
        elif pilih == '6': 
            print("Keluar dari menu pengepul")
            cursor.close() # untuk menutup
            connection.close() # putuskan dengan sql/database nya
            logout(id_user,) # pergi ke fungsi logout
            return #berhenti

        else:
            menu_pengepul("pengepul", id_user) #akan kembali ke menu jika angka di input tidak sesuai, hanya ada (1-6)

def login():
    while True: # digunakan ketika kita tidak tahu berapa kali loop harus berjalan, tetapi ingin program terus aktif
        connection, cursor = connect_db() #connect ke database
        if connection is None: #program berhenti jika tidak connect
            return

        clear_terminal() #membersihkan terminal dan dilanjut memasukkan username dan pw
        print("===== LOGIN SYSTEM =====") 
        username = input("Masukkan username : ")
        password = input("Masukkan password : ")

        try:
            cursor.execute("""
                SELECT id_user, nama_user, id_role
                FROM "user"
                WHERE nama_user = %s AND password_user = %s;
            """, (username, password))
            
            result = cursor.fetchone() 

            if not result:
                print("\nLogin gagal!! \nUsername atau password salah.")
                input("\nTekan enter untuk mencoba lagi")
                continue  #salah input dan langsung mencoba lagi

            id_user, nama_user, id_role = result
            print("\nLogin berhasil!") #login berhasil jika username dan password ada di data dan terdaftar

            # membaca angka id_role, dan di sesuaikan masing masing
            if id_role == 1:
                menu_admin(id_user)
            elif id_role == 2:
                menu_petani(id_user)
            elif id_role == 3:
                menu_pengepul(id_user) 

            return  # keluar dari login setelah menuju menu

        except Exception as e:
            print("Terjadi kesalahan:", e) 
            input("Enter untuk ulang") #jika error dan 

        finally:
            cursor.close()
            connection.close()

register() # memanggil menu register di awal program di run