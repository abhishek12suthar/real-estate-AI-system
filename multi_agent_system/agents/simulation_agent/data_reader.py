
# # enhanced_data_reader.py
# import pandas as pd
# import numpy as np
# import openpyxl
# from typing import Dict, Any, List
# import re

# class EnhancedDataReader:
#     def __init__(self, file_path: str):
#         self.file_path = file_path
#         self.simulador_data = None
#         self.simulacao_data = None
#         self.simulacao_formulas = None
#         self.load_data_with_formulas()
    
#     def load_data_with_formulas(self):
#         """Load data from both sheets, preserving formulas from Simulação"""
#         try:
#             # Load Simulador data (static values)
#             self.simulador_data = pd.read_excel(self.file_path, sheet_name='Simulador')
            
#             # Load Simulação data with formulas using openpyxl
#             workbook = openpyxl.load_workbook(self.file_path, data_only=False)
#             simulacao_sheet = workbook['Simulação']
            
#             # Extract data and formulas
#             self.simulacao_data = []
#             self.simulacao_formulas = {}
            
#             for row in simulacao_sheet.iter_rows(values_only=True):
#                 self.simulacao_data.append(row)
            
#             # Store formulas for key cells
#             formula_cells = {
#                 'max_installment': 'D14',  # Maximum installment (30% of income)
#                 'max_term': 'D15',         # Maximum term allowed
#                 'interest_rate': 'D16',    # Annual interest rate (formula)
#                 'subsidy': 'D17',          # Subsidy (formula)
#                 'max_financeable': 'D18',  # Maximum financeable amount (formula)
#                 'max_property_value': 'D19' # Maximum property value (formula)
#             }
            
#             for key, cell_ref in formula_cells.items():
#                 cell = simulacao_sheet[cell_ref]
#                 if cell.data_type == 'f':
#                     self.simulacao_formulas[key] = cell.value
#                 else:
#                     self.simulacao_formulas[key] = cell.value
            
#             print("✅ Data loaded successfully with formulas!")
#             print(f"Simulador data shape: {self.simulador_data.shape}")
#             print(f"Simulação formulas: {list(self.simulacao_formulas.keys())}")
            
#         except Exception as e:
#             print(f"❌ Error loading data: {e}")
    
#     def calculate_dynamic_values(self, user_data: Dict) -> Dict[str, Any]:
#         """Calculate dynamic values based on Simulação sheet formulas"""
#         try:
#             income = float(user_data.get('income', 0))
#             age = int(user_data.get('age', 35))
#             has_dependents = user_data.get('has_dependents', 'No') == 'Yes'
#             fgts_balance = float(user_data.get('fgts_balance', 0))
#             down_payment = float(user_data.get('down_payment', 0))
#             has_property = user_data.get('has_property', 'No') == 'Yes'
#             fgts_3_years = user_data.get('fgts_3_years', 'Yes') == 'Yes'
            
#             # Calculate values based on formulas from Simulação sheet
#             max_installment = income * 0.3  # 30% rule (D14 formula)
#             max_term = min(420, (80.5 - age) * 12)  # D15 formula
            
#             # Get interest rate from Simulador data based on income
#             interest_rate = self._get_interest_rate(income)
            
#             # Get subsidy based on income and dependents
#             subsidy = self._get_subsidy(income, has_dependents)
            
#             # Get maximum financeable amount from Simulador
#             max_financeable = self._get_max_financeable(income, max_term, user_data.get('payment_system', 'PRICE'))
            
#             # Calculate maximum property value (D19 formula logic)
#             max_property_value = self._calculate_max_property_value(
#                 max_financeable, down_payment, subsidy, fgts_balance, has_property
#             )
            
#             return {
#                 'max_installment': max_installment,
#                 'max_term': int(max_term),
#                 'interest_rate': interest_rate,
#                 'subsidy': subsidy,
#                 'max_financeable': max_financeable,
#                 'max_property_value': max_property_value,
#                 'monthly_payment': self._calculate_monthly_payment(max_financeable, max_term, interest_rate)
#             }
            
#         except Exception as e:
#             print(f"Error in dynamic calculation: {e}")
#             return {}
    
#     def _get_interest_rate(self, income: float) -> float:
#         """Get interest rate based on income from Simulador data"""
#         closest_row = self.find_closest_income(income)
#         if closest_row is not None:
#             return closest_row.get('Taxa de Juros', 0.0766) * 100  # Convert to percentage
#         return 7.66  # Default rate
    
#     def _get_subsidy(self, income: float, has_dependents: bool) -> float:
#         """Get subsidy amount based on income and dependents"""
#         closest_row = self.find_closest_income(income)
#         if closest_row is not None:
#             if has_dependents:
#                 return closest_row.get('Subsídio com dependente', 0)
#             else:
#                 return closest_row.get('Subsídio sem dependente', 0)
#         return 0
    
#     def _get_max_financeable(self, income: float, max_term: int, payment_system: str) -> float:
#         """Get maximum financeable amount based on income, term and payment system"""
#         closest_row = self.find_closest_income(income)
#         if closest_row is None:
#             return 0
        
#         if payment_system.upper() == 'PRICE':
#             if max_term <= 360:
#                 return closest_row.get('Financ. 360 meses (PRICE)', 0)
#             else:
#                 return closest_row.get('Financ. 420 meses (PRICE)', 0)
#         else:  # SAC
#             if max_term <= 360:
#                 return closest_row.get('Financ. 360 meses (SAC)', 0)
#             else:
#                 return closest_row.get('Financ. 420 meses (SAC)', 0)
    
#     def _calculate_max_property_value(self, max_financeable: float, down_payment: float, 
#                                    subsidy: float, fgts_balance: float, has_property: bool) -> float:
#         """Calculate maximum property value based on D19 formula logic"""
#         # This mimics the formula in D19: =SUM(N(D18), IF(C11="Sim", 0, N(C9)), N(C10), N(D17))
#         # Where:
#         # D18 = max_financeable
#         # C11 = has_property ("Sim" means already has property)
#         # C9 = fgts_balance (only if doesn't have property)
#         # C10 = down_payment
#         # D17 = subsidy
        
#         fgts_contribution = 0 if has_property else fgts_balance
        
#         return max_financeable + fgts_contribution + down_payment + subsidy
    
#     def _calculate_monthly_payment(self, amount: float, term: int, annual_rate: float) -> float:
#         """Calculate monthly payment using PRICE system"""
#         if amount <= 0 or term <= 0:
#             return 0
        
#         monthly_rate = annual_rate / 100 / 12
#         if monthly_rate == 0:
#             return amount / term
        
#         payment = amount * (monthly_rate * (1 + monthly_rate) ** term) / ((1 + monthly_rate) ** term - 1)
#         return round(payment, 2)
    
#     def find_closest_income(self, income: float) -> Dict[str, Any]:
#         """Find the closest income match in Simulador data"""
#         if self.simulador_data is None or self.simulador_data.empty:
#             return None
        
#         income_diff = abs(self.simulador_data['Renda'] - income)
#         closest_idx = income_diff.idxmin()
#         return self.simulador_data.iloc[closest_idx].to_dict()




# # data_reader.py
# import pandas as pd
# import openpyxl
# import os
# import re
# from typing import Dict, Any, Optional

# def read_excel_file(file_path):
#     """Read Excel file and extract all sheets"""
#     try:
#         return pd.read_excel(file_path, sheet_name=None)
#     except Exception as e:
#         print(f"Error reading {file_path}: {e}")
#         return {}

# class EnhancedDataReader:
#     def __init__(self, file_path: str):
#         self.file_path = file_path
#         self.all_data = read_excel_file(file_path)
        
#         # Extract both tables
#         self.simulador_df = self._extract_simulador_table()
#         self.simulacao_df = self._extract_simulacao_table()
        
#         # Keep backward compatibility for simulation_engine
#         self.simulador_data = self.simulador_df
        
#         print("Data loaded successfully!")
#         print(f"Simulador table shape: {self.simulador_df.shape}")
#         print(f"Simulação table shape: {self.simulacao_df.shape if self.simulacao_df is not None else 'None'}")

#     def _extract_simulador_table(self) -> pd.DataFrame:
#         """Extract the rate table from Simulador sheet"""
#         for sheet_name, df in self.all_data.items():
#             if 'simulador' in sheet_name.lower():
#                 # Clean the dataframe
#                 df = df.dropna(how='all')
#                 return df
        
#         # Look for sheet with Renda column
#         for sheet_name, df in self.all_data.items():
#             if 'Renda' in df.columns:
#                 df = df.dropna(how='all')
#                 return df
        
#         raise ValueError("Simulador table not found in Excel file")

#     def _extract_simulacao_table(self) -> pd.DataFrame:
#         """Extract the simulation parameters from Simulação sheet"""
#         for sheet_name, df in self.all_data.items():
#             if 'simula' in sheet_name.lower():
#                 return df.dropna(how='all')
#         return None

#     def find_closest_income_row(self, income: float) -> pd.Series:
#         """Find the closest income row in Simulador table"""
#         if self.simulador_df is None or self.simulador_df.empty:
#             return None
            
#         # Find rows with valid income values
#         valid_rows = self.simulador_df[self.simulador_df['Renda'].notna()]
        
#         # Find the closest income that is <= user's income
#         lower_incomes = valid_rows[valid_rows['Renda'] <= income]
        
#         if not lower_incomes.empty:
#             return lower_incomes.iloc[lower_incomes['Renda'].argmax()]
#         else:
#             # If no lower income, get the smallest available
#             return valid_rows.iloc[valid_rows['Renda'].argmin()]

#     def calculate_max_term(self, age: float) -> int:
#         """Calculate maximum term: MIN(420, (80.5 - age) * 12)"""
#         max_age = 80.5
#         calculated_term = (max_age - age) * 12
#         return min(int(calculated_term), 420)

#     def get_subsidy_amount(self, has_dependents: str, matched_row: pd.Series) -> float:
#         """Get subsidy amount based on dependents from the table"""
#         if has_dependents == 'Yes':
#             subsidy_col = 'Subsídio com dependente'
#         else:
#             subsidy_col = 'Subsídio sem dependente'
        
#         if subsidy_col in matched_row and pd.notna(matched_row[subsidy_col]):
#             return float(matched_row[subsidy_col])
#         return 0.0

#     def get_interest_rate(self, matched_row: pd.Series) -> float:
#         """Get interest rate from the matched row"""
#         if 'Taxa de Juros' in matched_row and pd.notna(matched_row['Taxa de Juros']):
#             rate = matched_row['Taxa de Juros']
#             # Convert to percentage if needed
#             if rate < 1:  # If it's decimal like 0.0766
#                 return rate * 100  # Convert to 7.66
#             return rate
#         return 7.66  # Default fallback

#     def get_financing_amount(self, matched_row: pd.Series, system: str, term: int) -> float:
#         """Get financing amount based on system and term"""
#         if system.upper() == 'PRICE':
#             if term <= 360:
#                 col_name = 'Financ. 360 meses (PRICE)'
#             else:
#                 col_name = 'Financ. 420 meses (PRICE)'
#         else:  # SAC
#             if term <= 360:
#                 col_name = 'Financ. 360 meses (SAC)'
#             else:
#                 col_name = 'Financ. 420 meses (SAC)'
        
#         if col_name in matched_row and pd.notna(matched_row[col_name]):
#             return float(matched_row[col_name])
#         return 0.0

#     def get_max_property_value(self, matched_row: pd.Series) -> float:
#         """Get maximum property value from the table"""
#         if 'Valor máximo do imóvel' in matched_row and pd.notna(matched_row['Valor máximo do imóvel']):
#             return float(matched_row['Valor máximo do imóvel'])
#         return 350000.0  # Default fallback

#     def calculate_monthly_payment(self, financing_amount: float, term: int, annual_interest_rate: float) -> float:
#         """Calculate monthly payment using PRICE formula"""
#         if financing_amount <= 0 or term <= 0:
#             return 0.0
        
#         monthly_rate = annual_interest_rate / 100 / 12
        
#         if monthly_rate == 0:
#             return financing_amount / term
        
#         # PRICE formula: PMT = P * (r * (1 + r)^n) / ((1 + r)^n - 1)
#         payment = financing_amount * (monthly_rate * (1 + monthly_rate) ** term) / ((1 + monthly_rate) ** term - 1)
#         return payment

#     def calculate_total_property_value(self, financing_amount: float, down_payment: float, 
#                                     subsidy: float, fgts_balance: float, has_fgts: str) -> float:
#         """Calculate total property value: financing + down_payment + subsidy + FGTS"""
#         fgts_amount = fgts_balance if has_fgts == 'Yes' else 0
#         return financing_amount + down_payment + subsidy + fgts_amount

#     def calculate_dynamic_values(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
#         """Perform exact calculations as in the Excel simulation table"""
#         try:
#             # Extract user data
#             income = float(user_data.get('income', 0))
#             age = float(user_data.get('age', 35))
#             has_dependents = user_data.get('has_dependents', 'No')
#             down_payment = float(user_data.get('down_payment', 0))
#             fgts_balance = float(user_data.get('fgts_balance', 0))
#             has_property = user_data.get('has_property', 'No')
#             has_fgts = user_data.get('has_fgts', 'No')
            
#             # Find matching row in Simulador table
#             matched_row = self.find_closest_income_row(income)
#             if matched_row is None:
#                 raise ValueError("No matching income row found in Simulador table")
            
#             # Calculate basic parameters (as in Excel formulas)
#             max_installment = income * 0.3  # Maximum installment (30% of income)
#             max_term = self.calculate_max_term(age)  # Maximum term allowed
            
#             # Get values from the matched row
#             interest_rate = self.get_interest_rate(matched_row)
#             subsidy = self.get_subsidy_amount(has_dependents, matched_row)
#             max_property_limit = self.get_max_property_value(matched_row)
            
#             # Get financing amounts for both systems
#             price_financing = self.get_financing_amount(matched_row, 'PRICE', max_term)
#             sac_financing = self.get_financing_amount(matched_row, 'SAC', max_term)
            
#             # Calculate monthly payments
#             price_monthly = self.calculate_monthly_payment(price_financing, max_term, interest_rate)
#             sac_monthly = self.calculate_monthly_payment(sac_financing, max_term, interest_rate)
            
#             # Calculate total property values
#             price_property_value = self.calculate_total_property_value(
#                 price_financing, down_payment, subsidy, fgts_balance, has_fgts
#             )
#             sac_property_value = self.calculate_total_property_value(
#                 sac_financing, down_payment, subsidy, fgts_balance, has_fgts
#             )
            
#             # Apply maximum property value limits
#             price_property_value = min(price_property_value, max_property_limit)
#             sac_property_value = min(sac_property_value, max_property_limit)
            
#             return {
#                 'max_installment': round(max_installment, 2),
#                 'max_term': max_term,
#                 'interest_rate': round(interest_rate, 4),
#                 'subsidy': round(subsidy, 2),
#                 'max_property_limit': round(max_property_limit, 2),
                
#                 'price_financing': round(price_financing, 2),
#                 'price_monthly': round(price_monthly, 2),
#                 'price_property_value': round(price_property_value, 2),
                
#                 'sac_financing': round(sac_financing, 2),
#                 'sac_monthly': round(sac_monthly, 2),
#                 'sac_property_value': round(sac_property_value, 2),
                
#                 'matched_income': matched_row['Renda'],
#                 'user_data': user_data
#             }
            
#         except Exception as e:
#             print(f"Error in dynamic calculation: {e}")
#             raise

# def main():
#     # Test with actual data
#     file_path = "Tabela_Financiamento_CEF _ Old.xlsx"
#     if os.path.exists(file_path):
#         data_reader = EnhancedDataReader(file_path)
        
#         # Test case from your first chat
#         test_data = {
#             'income': 5000,
#             'age': 35,
#             'has_dependents': 'No',
#             'down_payment': 10000,
#             'fgts_balance': 30000,
#             'has_property': 'No',
#             'has_fgts': 'Yes'
#         }
        
#         try:
#             results = data_reader.calculate_dynamic_values(test_data)
#             print("Test Results:")
#             print(f"Matched Income: R$ {results['matched_income']:,.2f}")
#             print(f"Maximum Installment: R$ {results['max_installment']:,.2f}")
#             print(f"Maximum Term: {results['max_term']} months")
#             print(f"Interest Rate: {results['interest_rate']}%")
#             print(f"Subsidy: R$ {results['subsidy']:,.2f}")
#             print(f"Max Property Limit: R$ {results['max_property_limit']:,.2f}")
#             print(f"\nPRICE System:")
#             print(f"  Financing: R$ {results['price_financing']:,.2f}")
#             print(f"  Monthly: R$ {results['price_monthly']:,.2f}")
#             print(f"  Property Value: R$ {results['price_property_value']:,.2f}")
#             print(f"\nSAC System:")
#             print(f"  Financing: R$ {results['sac_financing']:,.2f}")
#             print(f"  Monthly: R$ {results['sac_monthly']:,.2f}")
#             print(f"  Property Value: R$ {results['sac_property_value']:,.2f}")
            
#         except Exception as e:
#             print(f"Test failed: {e}")
#     else:
#         print(f"File {file_path} not found")

# if __name__ == "__main__":
#     main()


# data_reader.py
import pandas as pd
import openpyxl
import os
import re
from typing import Dict, Any, Optional

def read_excel_file(file_path):
    """Read Excel file and extract all sheets"""
    try:
        return pd.read_excel(file_path, sheet_name=None)
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return {}

class EnhancedDataReader:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.all_data = read_excel_file(file_path)
        
        # Extract both tables
        self.simulador_df = self._extract_simulador_table()
        self.simulacao_df = self._extract_simulacao_table()
        
        # Keep backward compatibility for simulation_engine
        self.simulador_data = self.simulador_df
        
        print("Data loaded successfully!")
        print(f"Simulador table shape: {self.simulador_df.shape}")
        print(f"Simulação table shape: {self.simulacao_df.shape if self.simulacao_df is not None else 'None'}")

    def _extract_simulador_table(self) -> pd.DataFrame:
        """Extract the rate table from Simulador sheet"""
        for sheet_name, df in self.all_data.items():
            if 'simulador' in sheet_name.lower():
                # Clean the dataframe
                df = df.dropna(how='all')
                return df
        
        # Look for sheet with Renda column
        for sheet_name, df in self.all_data.items():
            if 'Renda' in df.columns:
                df = df.dropna(how='all')
                return df
        
        raise ValueError("Simulador table not found in Excel file")

    def _extract_simulacao_table(self) -> Optional[pd.DataFrame]:
        """Extract the simulation parameters from Simulação sheet"""
        for sheet_name, df in self.all_data.items():
            if 'simula' in sheet_name.lower():
                return df.dropna(how='all')
        return None

    def find_closest_income_row(self, income: float) -> Optional[pd.Series]:
        """Find the closest income row in Simulador table"""
        if self.simulador_df is None or self.simulador_df.empty:
            return None
            
        # Find rows with valid income values
        valid_rows = self.simulador_df[self.simulador_df['Renda'].notna()]
        
        # Find the closest income that is <= user's income
        lower_incomes = valid_rows[valid_rows['Renda'] <= income]
        
        if not lower_incomes.empty:
            return lower_incomes.iloc[lower_incomes['Renda'].argmax()]
        else:
            # If no lower income, get the smallest available
            return valid_rows.iloc[valid_rows['Renda'].argmin()]

    def calculate_max_term(self, age: float) -> int:
        """Calculate maximum term: MIN(420, (80.5 - age) * 12)"""
        max_age = 80.5
        calculated_term = (max_age - age) * 12
        return min(int(calculated_term), 420)

    def get_subsidy_amount(self, has_dependents: str, matched_row: pd.Series) -> float:
        """Get subsidy amount based on dependents from the table"""
        if has_dependents == 'Yes':
            subsidy_col = 'Subsídio com dependente'
        else:
            subsidy_col = 'Subsídio sem dependente'
        
        if subsidy_col in matched_row and pd.notna(matched_row[subsidy_col]):
            return float(matched_row[subsidy_col])
        return 0.0

    def get_interest_rate(self, matched_row: pd.Series) -> float:
        """Get interest rate from the matched row"""
        if 'Taxa de Juros' in matched_row and pd.notna(matched_row['Taxa de Juros']):
            rate = matched_row['Taxa de Juros']
            # Convert to percentage if needed
            if rate < 1:  # If it's decimal like 0.0766
                return rate * 100  # Convert to 7.66
            return rate
        return 7.66  # Default fallback

    def get_financing_amount(self, matched_row: pd.Series, system: str, term: int) -> float:
        """Get financing amount based on system and term"""
        if system.upper() == 'PRICE':
            if term <= 360:
                col_name = 'Financ. 360 meses (PRICE)'
            else:
                col_name = 'Financ. 420 meses (PRICE)'
        else:  # SAC
            if term <= 360:
                col_name = 'Financ. 360 meses (SAC)'
            else:
                col_name = 'Financ. 420 meses (SAC)'
        
        if col_name in matched_row and pd.notna(matched_row[col_name]):
            return float(matched_row[col_name])
        return 0.0

    def get_max_property_value(self, matched_row: pd.Series) -> float:
        """Get maximum property value from the table"""
        # Try both Portuguese and English column names
        col_names = ['Valor máximo do imóvel', 'Maximum property value', 'Max property value']
        for col_name in col_names:
            if col_name in matched_row and pd.notna(matched_row[col_name]):
                return float(matched_row[col_name])
        return 350000.0  # Default fallback

    def calculate_monthly_payment(self, financing_amount: float, term: int, annual_interest_rate: float) -> float:
        """Calculate monthly payment using PRICE formula"""
        if financing_amount <= 0 or term <= 0:
            return 0.0
        
        monthly_rate = annual_interest_rate / 100 / 12
        
        if monthly_rate == 0:
            return financing_amount / term
        
        # PRICE formula: PMT = P * (r * (1 + r)^n) / ((1 + r)^n - 1)
        payment = financing_amount * (monthly_rate * (1 + monthly_rate) ** term) / ((1 + monthly_rate) ** term - 1)
        return payment

    def calculate_total_property_value(self, financing_amount: float, down_payment: float, 
                                    subsidy: float, fgts_balance: float, has_fgts: str) -> float:
        """Calculate total property value: financing + down_payment + subsidy + FGTS"""
        fgts_amount = fgts_balance if has_fgts == 'Yes' else 0
        return financing_amount + down_payment + subsidy + fgts_amount

    def calculate_dynamic_values(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform exact calculations as in the Excel simulation table"""
        try:
            # Extract user data
            income = float(user_data.get('income', 0))
            age = float(user_data.get('age', 35))
            has_dependents = user_data.get('has_dependents', 'No')
            down_payment = float(user_data.get('down_payment', 0))
            fgts_balance = float(user_data.get('fgts_balance', 0))
            has_property = user_data.get('has_property', 'No')
            has_fgts = user_data.get('has_fgts', 'No')
            
            # Find matching row in Simulador table
            matched_row = self.find_closest_income_row(income)
            if matched_row is None:
                raise ValueError("No matching income row found in Simulador table")
            
            # Calculate basic parameters (as in Excel formulas)
            max_installment = income * 0.3  # Maximum installment (30% of income)
            max_term = self.calculate_max_term(age)  # Maximum term allowed
            
            # Get values from the matched row
            interest_rate = self.get_interest_rate(matched_row)
            subsidy = self.get_subsidy_amount(has_dependents, matched_row)
            max_property_limit = self.get_max_property_value(matched_row)
            
            # Get financing amounts for both systems
            price_financing = self.get_financing_amount(matched_row, 'PRICE', max_term)
            sac_financing = self.get_financing_amount(matched_row, 'SAC', max_term)
            
            # Calculate monthly payments
            price_monthly = self.calculate_monthly_payment(price_financing, max_term, interest_rate)
            sac_monthly = self.calculate_monthly_payment(sac_financing, max_term, interest_rate)
            
            # Calculate total property values
            price_property_value = self.calculate_total_property_value(
                price_financing, down_payment, subsidy, fgts_balance, has_fgts
            )
            sac_property_value = self.calculate_total_property_value(
                sac_financing, down_payment, subsidy, fgts_balance, has_fgts
            )
            
            # Apply maximum property value limits
            price_property_value = min(price_property_value, max_property_limit)
            sac_property_value = min(sac_property_value, max_property_limit)
            
            return {
                'max_installment': round(max_installment, 2),
                'max_term': max_term,
                'interest_rate': round(interest_rate, 4),
                'subsidy': round(subsidy, 2),
                'max_property_limit': round(max_property_limit, 2),
                
                'price_financing': round(price_financing, 2),
                'price_monthly': round(price_monthly, 2),
                'price_property_value': round(price_property_value, 2),
                
                'sac_financing': round(sac_financing, 2),
                'sac_monthly': round(sac_monthly, 2),
                'sac_property_value': round(sac_property_value, 2),
                
                'matched_income': matched_row['Renda'],
                'user_data': user_data
            }
            
        except Exception as e:
            print(f"Error in dynamic calculation: {e}")
            raise