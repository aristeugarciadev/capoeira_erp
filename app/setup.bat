@echo off
echo ===============================
echo SETUP DO PROJETO CAPOEIRA ERP
echo ===============================

echo Criando ambiente virtual...
python -m venv venv

echo Ativando ambiente virtual...
call venv\Scripts\activate

echo Atualizando pip...
python -m pip install --upgrade pip

echo Instalando dependencias...
pip install -r requirements.txt

echo ===============================
echo SETUP FINALIZADO COM SUCESSO
echo ===============================
pause
