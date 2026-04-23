# # main_enhanced.py
# import os
# import sys
# import pandas as pd
# from data_reader import read_excel_file
# from financial_advisor import FinancialAdvisor
# from chatbot_structure import EnhancedFinancingChatbot


# class EnhancedDataReader:
#     """Light wrapper to provide `simulador_data` DataFrame expected by the engine.

#     It loads the Excel file using `data_reader.read_excel_file` and tries to find a sheet
#     containing a 'Renda' column (rates table). If not found, it uses the first sheet.
#     """
#     def __init__(self, file_path: str):
#         self.file_path = file_path
#         data = read_excel_file(file_path)
#         # Find a sheet with 'Renda' column
#         df = None
#         for name, sheet_df in data.items():
#             cols = [c for c in sheet_df.columns]
#             if any(str(c).strip().lower() == 'renda' for c in cols):
#                 df = sheet_df.copy()
#                 break

#         if df is None and data:
#             # Fallback to first sheet
#             first_name = next(iter(data.keys()))
#             df = data[first_name].copy()

#         # If no Excel data found, try to load sample CSV from data/ or create a small fallback
#         if df is None:
#             sample_csv = os.path.join('data', 'sample_rates.csv')
#             if os.path.exists(sample_csv):
#                 try:
#                     df = pd.read_csv(sample_csv)
#                 except Exception:
#                     df = None

#         if df is None:
#             # Minimal fallback table to allow simulation to run
#             df = pd.DataFrame({
#                 'Renda': [1500, 2000, 4000, 5000],
#                 'Taxa de Juros': [0.0425, 0.0425, 0.0766, 0.0766],
#                 'Financ. 360 meses (PRICE)': [86131.84, 116112.98, 193397, 201747],
#                 'Financ. 420 meses (PRICE)': [92420.99, 124591.30, 200224, 208868],
#                 '1ª Parcela': [449.99, 599.99, 899.99, 999.99],
#                 'Financ. 360 meses (SAC)': [67299.29, 90725.13, 150322, 156812]
#             })

#         self.simulador_data = df

# def main_enhanced():
#     """Main function with enhanced data reading using both sheets"""
#     try:
#         # Initialize enhanced data reader
#         # Accept spreadsheet path as first CLI argument to ensure we use the real reader
#         file_path = sys.argv[1] if len(sys.argv) > 1 else "Tabela_Financiamento_CEF _ Old.xlsx"
#         print(f"Using data file: {file_path}")
#         data_reader = EnhancedDataReader(file_path)
        
#         # Initialize financial advisor with enhanced reader
#         financial_advisor = FinancialAdvisor(data_reader)
        
#         # Initialize chatbot
#         chatbot = EnhancedFinancingChatbot(data_reader)
#         chatbot.financial_advisor = financial_advisor  # Use enhanced advisor
        
#         print("🏠 CEF Financing Simulation Chatbot (Enhanced)")
#         print("=" * 60)
#         print("I'll ask you 9 questions to simulate your financing options.")
#         print("This uses actual CEF formulas from both Excel sheets.")
#         print("Type 'quit' at any time to exit.\n")
        
#         # Start conversation
#         print(chatbot.start_conversation())
        
#         while True:
#             user_input = input("\n➡️  Your answer: ").strip()
            
#             if user_input.lower() in ['quit', 'exit', 'stop']:
#                 print("Simulation cancelled.")
#                 break
            
#             result = chatbot.process_answer(user_input)
            
#             if result['status'] == 'next_question':
#                 print(f"\n{result['question']}")
#             elif result['status'] == 'completed':
#                 print("\n" + "=" * 60)
#                 print("✅ ALL QUESTIONS ANSWERED!")
#                 print("Running enhanced simulation using CEF formulas...\n")
                
#                 # Run simulation with enhanced engine
#                 simulation_results = chatbot.run_simulation()
#                 print(simulation_results)
                
#                 # Show collected data
#                 print("\n📋 COLLECTED INFORMATION:")
#                 for key, value in chatbot.user_responses.items():
#                     print(f"- {key.replace('_', ' ').title()}: {value}")
                
#                 break
                
#     except Exception as e:
#         print(f"❌ Error: {e}")
#         print("Please check if the Excel file path is correct.")

# if __name__ == "__main__":
#     main_enhanced()


# # main_enhanced.py
# import os
# import sys
# import pandas as pd
# from data_reader import read_excel_file
# from financial_advisor import FinancialAdvisor
# from chatbot_structure import EnhancedFinancingChatbot

# class EnhancedDataReader:
#     """Light wrapper to provide `simulador_data` DataFrame expected by the engine."""
#     def __init__(self, file_path: str):
#         self.file_path = file_path
#         data = read_excel_file(file_path)
#         # Find a sheet with 'Renda' column
#         df = None
#         for name, sheet_df in data.items():
#             cols = [c for c in sheet_df.columns]
#             if any(str(c).strip().lower() == 'renda' for c in cols):
#                 df = sheet_df.copy()
#                 break

#         if df is None and data:
#             # Fallback to first sheet
#             first_name = next(iter(data.keys()))
#             df = data[first_name].copy()

#         # If no Excel data found, try to load sample CSV from data/ or create a small fallback
#         if df is None:
#             sample_csv = os.path.join('data', 'sample_rates.csv')
#             if os.path.exists(sample_csv):
#                 try:
#                     df = pd.read_csv(sample_csv)
#                 except Exception:
#                     df = None

#         if df is None:
#             # Minimal fallback table to allow simulation to run
#             df = pd.DataFrame({
#                 'Renda': [1500, 2000, 4000, 5000],
#                 'Taxa de Juros': [0.0425, 0.0425, 0.0766, 0.0766],
#                 'Financ. 360 meses (PRICE)': [86131.84, 116112.98, 193397, 201747],
#                 'Financ. 420 meses (PRICE)': [92420.99, 124591.30, 200224, 208868],
#                 '1ª Parcela': [449.99, 599.99, 899.99, 999.99],
#                 'Financ. 360 meses (SAC)': [67299.29, 90725.13, 150322, 156812]
#             })

#         self.simulador_data = df

# def main_enhanced():
#     """Main function with enhanced data reading using both sheets in Portuguese"""
#     try:
#         # Initialize enhanced data reader
#         file_path = sys.argv[1] if len(sys.argv) > 1 else "Tabela_Financiamento_CEF _ Old.xlsx"
#         print(f"Usando arquivo de dados: {file_path}")
#         data_reader = EnhancedDataReader(file_path)
        
#         # Initialize financial advisor with enhanced reader
#         financial_advisor = FinancialAdvisor(data_reader)
        
#         # Initialize chatbot
#         chatbot = EnhancedFinancingChatbot(data_reader)
#         chatbot.financial_advisor = financial_advisor  # Use enhanced advisor
        
#         print("🏠 Chatbot de Simulação de Financiamento CEF (Avançado)")
#         print("=" * 60)
#         print("Vou fazer 8 perguntas para simular suas opções de financiamento.")
#         print("Isso usa fórmulas reais da CEF de ambas as planilhas do Excel.")
#         print("Digite 'sair' a qualquer momento para encerrar.\n")
        
#         # Start conversation
#         print(chatbot.start_conversation())
        
#         while True:
#             user_input = input("\n➡️  Sua resposta: ").strip()
            
#             if user_input.lower() in ['sair', 'exit', 'stop', 'quit']:
#                 print("Simulação cancelada.")
#                 break
            
#             result = chatbot.process_answer(user_input)
            
#             if result['status'] == 'next_question':
#                 print(f"\n{result['question']}")
#             elif result['status'] == 'completed':
#                 print("\n" + "=" * 60)
#                 print("✅ TODAS AS PERGUNTAS RESPONDIDAS!")
#                 print("Executando simulação avançada usando fórmulas da CEF...\n")
                
#                 # Run simulation with enhanced engine
#                 simulation_results = chatbot.run_simulation()
#                 print(simulation_results)
                
#                 # Show collected data
#                 print("\n📋 INFORMAÇÕES COLETADAS:")
#                 for key, value in chatbot.user_responses.items():
#                     print(f"- {key.replace('_', ' ').title()}: {value}")
                
#                 break
                
#     except Exception as e:
#         print(f"❌ Erro: {e}")
#         print("Por favor, verifique se o caminho do arquivo Excel está correto.")

# if __name__ == "__main__":
#     main_enhanced()


# # main_enhanced.py
# import os
# import sys
# import pandas as pd
# from data_reader import EnhancedDataReader
# from financial_advisor import FinancialAdvisor
# from chatbot_structure import EnhancedFinancingChatbot

# def main_enhanced():
#     """Main function with enhanced data reading using both sheets"""
#     try:
#         # Initialize enhanced data reader
#         file_path = sys.argv[1] if len(sys.argv) > 1 else "Tabela_Financiamento_CEF _ Old.xlsx"
#         print(f"Using data file: {file_path}")
#         data_reader = EnhancedDataReader(file_path)
        
#         # Initialize financial advisor with enhanced reader
#         financial_advisor = FinancialAdvisor(data_reader)
        
#         # Initialize chatbot
#         chatbot = EnhancedFinancingChatbot(data_reader)
#         chatbot.financial_advisor = financial_advisor
        
#         print("CEF Financing Simulation Chatbot")
#         print("=" * 60)
#         print("I'll ask you questions to simulate your financing options.")
#         print("This uses actual CEF formulas from Excel sheets.")
#         print("Type 'quit' at any time to exit.\n")
        
#         # Start conversation
#         print(chatbot.start_conversation())
        
#         while True:
#             user_input = input("\nYour answer: ").strip()
            
#             if user_input.lower() in ['quit', 'exit', 'stop']:
#                 print("Simulation cancelled.")
#                 break
            
#             result = chatbot.process_answer(user_input)
            
#             if result['status'] == 'next_question':
#                 print(f"\n{result['question']}")
#             elif result['status'] == 'completed':
#                 print("\n" + "=" * 60)
#                 print("ALL QUESTIONS ANSWERED!")
#                 print("Running simulation using CEF formulas...\n")
                
#                 # Run simulation with enhanced engine
#                 simulation_results = chatbot.run_simulation()
#                 print(simulation_results)
                
#                 # Show collected data
#                 print("\nCOLLECTED INFORMATION:")
#                 for key, value in chatbot.user_responses.items():
#                     print(f"- {key.replace('_', ' ').title()}: {value}")
                
#                 break
                
#     except Exception as e:
#         print(f"Error: {e}")
#         print("Please check if the Excel file path is correct.")

# if __name__ == "__main__":
#     main_enhanced()


# main_enhanced.py - UPDATED FOR PORTUGUESE
import sys
from data_reader import EnhancedDataReader
from chatbot_structure import EnhancedFinancingChatbot

def main_enhanced():
    """Main function for CEF financing chatbot IN PORTUGUESE"""
    try:
        # Get file path from command line or use default
        file_path = sys.argv[1] if len(sys.argv) > 1 else "Tabela_Financiamento_CEF _ Old.xlsx"
        print(f"Usando arquivo de dados: {file_path}")
        
        # Initialize data reader
        data_reader = EnhancedDataReader(file_path)
        
        # Initialize chatbot
        chatbot = EnhancedFinancingChatbot(data_reader)
        
        print("\n" + "=" * 60)
        print("🏠 CEF Financing Simulation Chatbot")
        print("=" * 60)
        print("I'll ask you 8 questions to simulate your financing options.")
        print("Type 'exit' at any time to quit.\n")
        
        # Start conversation
        print(chatbot.start_conversation())
        
        while True:
            user_input = input("\n➡️  Your answer: ").strip()
            
            if user_input.lower() in ['exit', 'quit', 'stop', 'bye']:
                print("Simulation cancelled.")
                break
            
            # Process user answer
            result = chatbot.process_answer(user_input)
            
            if result['status'] == 'next_question':
                print(f"\n{result['question']}")
            elif result['status'] == 'completed':
                print("\n" + "=" * 60)
                print("✅ ALL QUESTIONS ANSWERED!")
                print("Running simulation using CEF formulas...\n")
                
                # Run simulation
                simulation_results = chatbot.run_simulation()
                print(simulation_results)
                
                # Show collected data
                print("\n📋 INFORMAÇÕES COLETADAS:")
                for key, value in chatbot.user_responses.items():
                    print(f"- {key.replace('_', ' ').title()}: {value}")
                
                break
                
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    main_enhanced()