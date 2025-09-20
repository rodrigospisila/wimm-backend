#!/usr/bin/env python3
"""
Script de teste para validar as APIs do backend Wimm
"""

import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://localhost:5000/api"

class WimmAPITester:
    def __init__(self):
        self.access_token = None
        self.user_id = None
        self.session = requests.Session()
        
    def test_user_registration(self):
        """Testa o registro de usuário"""
        print("🧪 Testando registro de usuário...")
        
        user_data = {
            "name": "Teste Usuario",
            "email": f"teste_{datetime.now().timestamp()}@exemplo.com",
            "password": "senha123A"
        }
        
        response = self.session.post(f"{BASE_URL}/auth/register", json=user_data)
        
        if response.status_code == 201:
            data = response.json()
            self.access_token = data.get('access_token')
            self.user_id = data.get('user', {}).get('id')
            self.session.headers.update({'Authorization': f'Bearer {self.access_token}'})
            print("✅ Registro de usuário bem-sucedido")
            return True
        else:
            print(f"❌ Falha no registro: {response.status_code} - {response.text}")
            return False
    
    def test_user_login(self):
        """Testa o login de usuário"""
        print("🧪 Testando login de usuário...")
        
        login_data = {
            "email": "teste@exemplo.com",
            "password": "senha123A"
        }
        
        response = self.session.post(f"{BASE_URL}/auth/login", json=login_data)
        
        if response.status_code == 200:
            print("✅ Login bem-sucedido")
            return True
        else:
            print(f"❌ Falha no login: {response.status_code} - {response.text}")
            return False
    
    def test_wallet_creation(self):
        """Testa a criação de carteira"""
        print("🧪 Testando criação de carteira...")
        
        wallet_data = {
            "name": "Carteira Teste",
            "type": "checking",
            "initial_balance": 1000.00,
            "bank_code": "001"
        }
        
        response = self.session.post(f"{BASE_URL}/wallets/", json=wallet_data)
        
        if response.status_code == 201:
            data = response.json()
            self.wallet_id = data.get('wallet', {}).get('id')
            print("✅ Criação de carteira bem-sucedida")
            return True
        else:
            print(f"❌ Falha na criação de carteira: {response.status_code} - {response.text}")
            return False
    
    def test_category_creation(self):
        """Testa a criação de categoria"""
        print("🧪 Testando criação de categoria...")
        
        category_data = {
            "name": "Alimentação",
            "type": "expense",
            "color": "#FF5722"
        }
        
        response = self.session.post(f"{BASE_URL}/categories/", json=category_data)
        
        if response.status_code == 201:
            data = response.json()
            self.category_id = data.get('category', {}).get('id')
            print("✅ Criação de categoria bem-sucedida")
            return True
        else:
            print(f"❌ Falha na criação de categoria: {response.status_code} - {response.text}")
            return False
    
    def test_transaction_creation(self):
        """Testa a criação de transação"""
        print("🧪 Testando criação de transação...")
        
        transaction_data = {
            "description": "Compra no supermercado",
            "amount": 150.75,
            "type": "expense",
            "wallet_id": getattr(self, 'wallet_id', 1),
            "category_id": getattr(self, 'category_id', 1),
            "date": datetime.now().isoformat(),
            "notes": "Compras da semana"
        }
        
        response = self.session.post(f"{BASE_URL}/transactions/", json=transaction_data)
        
        if response.status_code == 201:
            data = response.json()
            self.transaction_id = data.get('transaction', {}).get('id')
            print("✅ Criação de transação bem-sucedida")
            return True
        else:
            print(f"❌ Falha na criação de transação: {response.status_code} - {response.text}")
            return False
    
    def test_get_transactions(self):
        """Testa a listagem de transações"""
        print("🧪 Testando listagem de transações...")
        
        response = self.session.get(f"{BASE_URL}/transactions/")
        
        if response.status_code == 200:
            data = response.json()
            transactions = data.get('transactions', [])
            print(f"✅ Listagem de transações bem-sucedida ({len(transactions)} transações)")
            return True
        else:
            print(f"❌ Falha na listagem de transações: {response.status_code} - {response.text}")
            return False
    
    def test_get_wallets_summary(self):
        """Testa o resumo de carteiras"""
        print("🧪 Testando resumo de carteiras...")
        
        response = self.session.get(f"{BASE_URL}/wallets/summary")
        
        if response.status_code == 200:
            data = response.json()
            summary = data.get('summary', {})
            print(f"✅ Resumo de carteiras bem-sucedido (Saldo total: R$ {summary.get('total_balance', 0)})")
            return True
        else:
            print(f"❌ Falha no resumo de carteiras: {response.status_code} - {response.text}")
            return False
    
    def test_credit_card_creation(self):
        """Testa a criação de cartão de crédito"""
        print("🧪 Testando criação de cartão de crédito...")
        
        card_data = {
            "name": "Cartão Teste",
            "limit": 5000.00,
            "closing_day": 15,
            "due_day": 25,
            "bank_code": "001"
        }
        
        response = self.session.post(f"{BASE_URL}/credit-cards/", json=card_data)
        
        if response.status_code == 201:
            data = response.json()
            self.card_id = data.get('credit_card', {}).get('id')
            print("✅ Criação de cartão de crédito bem-sucedida")
            return True
        else:
            print(f"❌ Falha na criação de cartão de crédito: {response.status_code} - {response.text}")
            return False
    
    def test_database_connection(self):
        """Testa a conexão com o banco de dados"""
        print("🧪 Testando conexão com banco de dados...")
        
        response = self.session.get(f"{BASE_URL}/auth/me")
        
        if response.status_code in [200, 401]:  # 401 é esperado se não autenticado
            print("✅ Conexão com banco de dados funcionando")
            return True
        else:
            print(f"❌ Falha na conexão com banco de dados: {response.status_code}")
            return False
    
    def run_all_tests(self):
        """Executa todos os testes"""
        print("🚀 Iniciando testes da API Wimm\n")
        
        tests = [
            ("Conexão com banco", self.test_database_connection),
            ("Registro de usuário", self.test_user_registration),
            ("Criação de carteira", self.test_wallet_creation),
            ("Criação de categoria", self.test_category_creation),
            ("Criação de transação", self.test_transaction_creation),
            ("Listagem de transações", self.test_get_transactions),
            ("Resumo de carteiras", self.test_get_wallets_summary),
            ("Criação de cartão de crédito", self.test_credit_card_creation),
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            try:
                if test_func():
                    passed += 1
                print()  # Linha em branco entre testes
            except Exception as e:
                print(f"❌ Erro no teste '{test_name}': {str(e)}\n")
        
        print(f"📊 Resultado dos testes: {passed}/{total} passaram")
        
        if passed == total:
            print("🎉 Todos os testes passaram! API funcionando corretamente.")
            return True
        else:
            print("⚠️  Alguns testes falharam. Verifique os logs acima.")
            return False

def main():
    """Função principal"""
    tester = WimmAPITester()
    
    try:
        success = tester.run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Testes interrompidos pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Erro inesperado: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
