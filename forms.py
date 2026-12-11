# Pertemuan 12

# forms.py
from flask_wtf import FlaskForm
from wtforms import (StringField, IntegerField, SelectField,
                     TextAreaField, PasswordField, SubmitField)
from wtforms.validators import (DataRequired, InputRequired, Length,
                                NumberRange, Email)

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