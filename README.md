# 🧠 STRESS: Aplikasi prediksi stres

## 📌 Deskripsi Proyek

Project ini merupakan aplikasi berbasis **Kecerdasan Buatan (Artificial Intelligence)** yang bertujuan untuk melakukan **klasifikasi jenis dan tingkat stres** berdasarkan data kuesioner. Aplikasi ini dikembangkan menggunakan **Python** dengan antarmuka grafis **PyQt5**, serta menerapkan beberapa algoritma machine learning seperti **Support Vector Machine (SVM)**, **Random Forest**, **K-Nearest Neighbor (KNN)**, dan **Decision Tree**.

Pengguna dapat mengisi kuesioner secara interaktif, kemudian sistem akan memproses data dan menampilkan hasil prediksi secara langsung. Aplikasi ini dirancang sebagai media pembelajaran dan alat bantu analisis kondisi stres, bukan sebagai alat diagnosis medis.

---

## 🎯 Tujuan Project

* Mengimplementasikan algoritma kecerdasan buatan untuk klasifikasi stres.
* Mengembangkan aplikasi GUI berbasis Python (PyQt5).
* Mengklasifikasikan **jenis stres** (Eustress, Distress, No Stress).
* Menentukan **tingkat stres** (rendah, sedang, tinggi).
* Meningkatkan pemahaman tentang penerapan AI pada bidang kesehatan mental.

---

## 📊 Dataset

Dataset yang digunakan berasal dari **Kaggle**, pada link : https://www.kaggle.com/datasets/mdsultanulislamovi/student-stress-monitoring-datasets?resource=downloadberisi hasil survei terhadap **843 mahasiswa usia 18–21 tahun**.
Data dikumpulkan menggunakan skala Likert dan mencakup beberapa kategori berikut:

### 🔹 Faktor Psikologis

* anxiety_level
* self_esteem
* mental_health_history
* depression

### 🔹 Faktor Fisiologis

* headache
* blood_pressure
* sleep_quality
* breathing_problem

### 🔹 Faktor Lingkungan

* noise_level
* living_conditions
* safety
* basic_needs

### 🔹 Faktor Akademik

* academic_performance
* study_load
* teacher_student_relationship
* future_career_concerns

### 🔹 Faktor Sosial

* social_support
* peer_pressure
* extracurricular_activities
* bullying

### 🎯 Target Output

* **Jenis stres:** Eustress, Distress, No Stress
* **Tingkat stres:** 0 (Rendah), 1 (Sedang), 2 (Tinggi)

---

## 🧠 Metode Kecerdasan Buatan

Model yang digunakan dalam proyek ini:

* **Support Vector Machine (SVM)**
* **Random Forest**
* **K-Nearest Neighbor (KNN)**
* **Decision Tree**

Model terbaik dipilih berdasarkan nilai akurasi tertinggi dari hasil pengujian.

---

## ⚙️ Alur Sistem

1. Pengguna membuka aplikasi.
2. Memilih jenis prediksi (Jenis Stres / Tingkat Stres).
3. Mengisi kuesioner sesuai pertanyaan yang ditampilkan.
4. Sistem melakukan preprocessing data.
5. Model AI melakukan prediksi.
6. Hasil ditampilkan langsung pada aplikasi.

---

## 🖥️ Fitur Aplikasi

* Antarmuka interaktif berbasis PyQt5
* Kuesioner bertahap dan mudah digunakan
* Prediksi otomatis menggunakan model AI
* Fitur petunjuk penggunaan aplikasi
* Tampilan hasil yang jelas dan informatif

---

## 📂 Struktur Folder (Contoh)

```
📁 stress-ai-app
│
├── 📁 model
│   ├── dataset1_svm.pkl
│   ├── dataset1_rf.pkl
│   ├── dataset1_knn.pkl
│   └── dataset1_dt.pkl
│   ├── dataset2_svm.pkl
│   ├── dataset2_rf.pkl
│   ├── dataset2_knn.pkl
│   └── dataset2_dt.pkl
│
├── 📁 dataset
│   ├── Stress_dataset.csv
│   └── StressLevelDataset.csv
│
│
├── Laporan Prediksi Stress.pdf
├── README.md
├── jenisStress.ipynb
├── levelStress.ipynb
└── stress.py
```

---

## 🧪 Teknologi yang Digunakan

* Python 3.x
* PyQt5
* Scikit-learn
* Pandas
* NumPy
* Joblib

---

## ▶️ Cara Menjalankan Aplikasi

1. Clone repository:

```bash
git clone https://github.com/hndrahaa/stress.git
```

2. Masuk ke folder project:

```bash
cd stress
```

3. Jalankan aplikasi:

```bash
python stress.py
```

---

## ⚠️ Catatan

Aplikasi ini hanya bersifat **edukatif dan informatif**, bukan sebagai pengganti diagnosis profesional di bidang kesehatan mental.

---

## 👨‍💻 Pengembang

**Nama:** Hendra Ahmad Yani
**Program Studi:** Teknik Informatika
**Mata Kuliah:** Aplikasi Kecerdasan Buatan

---

## 📜 Lisensi

Proyek ini dibuat untuk keperluan akademik dan pembelajaran.
