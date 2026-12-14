# forms.py
from flask_wtf import FlaskForm
from wtforms import (StringField, IntegerField, SelectField,
                     TextAreaField, PasswordField, SubmitField)
from wtforms.validators import (DataRequired, InputRequired, Length,
                                NumberRange, Email, Optional)

class BarangForm(FlaskForm):
    nama = StringField("Nama barang", validators=[DataRequired(), Length(3, 50)])
    kategori_id = SelectField("Kategori", coerce=int)   # choices diisi di route (P14)
    harga = IntegerField("Harga satuan (Rp)", validators=[InputRequired(), NumberRange(min=1)])
    stok = IntegerField("Stok saat ini", validators=[InputRequired(), NumberRange(min=0)])
    stok_min = IntegerField("Stok minimum", validators=[InputRequired(), NumberRange(min=0)])
    submit = SubmitField("Simpan")

class KontakForm(FlaskForm):
    nama = StringField("Nama", validators=[DataRequired(), Length(3, 50)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    pesan = TextAreaField("Pesan", validators=[DataRequired(), Length(10, 500)])
    submit = SubmitField("Kirim")

class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Masuk")

class TokoMitraForm(FlaskForm):
    nama = StringField("Nama Toko Mitra", validators=[DataRequired(), Length(3, 100)])
    alamat = TextAreaField("Alamat Lengkap Cabang", validators=[DataRequired(), Length(5, 200)])
    telepon = StringField("Nomor Telepon / WhatsApp", validators=[Optional(), Length(8, 20)])
    username = StringField("Username Akun Mitra", validators=[DataRequired(), Length(4, 50)])
    password = PasswordField("Password Akun Mitra", validators=[DataRequired(), Length(6, 50)])
    submit = SubmitField("Simpan Toko & Akun")

class PermintaanBarangForm(FlaskForm):
    barang_id = SelectField("Pilih Barang dari Gudang", coerce=int, validators=[DataRequired()])
    jumlah = IntegerField("Jumlah Diminta", validators=[InputRequired(), NumberRange(min=1)])
    catatan = StringField("Catatan Kebutuhan (Opsional)", validators=[Optional(), Length(max=200)])
    submit = SubmitField("Ajukan Permintaan")