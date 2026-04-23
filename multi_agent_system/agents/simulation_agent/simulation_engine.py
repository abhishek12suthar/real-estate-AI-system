# ## simulation_engine.py - COMPLETELY FIXED VERSION
# import pandas as pd
# from typing import Dict, List, Any, Optional
# import math

# class SimulationEngine:
#     def __init__(self, data_reader):
#         self.data_reader = data_reader
#         self.simulador_data = data_reader.simulador_data
        
#     def calculate_max_term(self, age: int) -> int:
#         """Calculate maximum financing term based on age"""
#         max_age = 80.5  # Maximum age limit (80 years and 6 months)
#         absolute_max_term = 420  # 35 years in months
        
#         calculated_term = (max_age - age) * 12
#         return min(int(calculated_term), absolute_max_term)
    
#     def find_income_match(self, income: float) -> Optional[pd.Series]:
#         """Find the closest income match in the simulation data"""
#         if self.simulador_data is None or self.simulador_data.empty:
#             return None
            
#         # Find the closest income that is <= user's income
#         valid_rows = self.simulador_data[self.simulador_data['Renda'] <= income]
        
#         if not valid_rows.empty:
#             # Get the highest income that is <= user's income
#             return valid_rows.iloc[valid_rows['Renda'].argmax()]
#         else:
#             # If no lower income, get the smallest available
#             return self.simulador_data.iloc[self.simulador_data['Renda'].argmin()]
    
#     def calculate_subsidy(self, has_dependents: str, income: float, matched_row: pd.Series) -> float:
#         """Calculate subsidy based on dependents and income level - FIXED"""
        
#         # Check if income is above subsidy threshold (around R$ 4400)
#         if income > 4400:
#             return 0.0  # No subsidy for higher incomes
        
#         if has_dependents == 'Yes':
#             subsidy_col = 'Subsídio com dependente'
#         else:
#             subsidy_col = 'Subsídio sem dependente'
        
#         # Get subsidy from the matched row if available
#         if subsidy_col in matched_row and pd.notna(matched_row[subsidy_col]) and matched_row[subsidy_col] != '-':
#             return float(matched_row[subsidy_col])
        
#         # Fallback calculation if not in table
#         if has_dependents == 'Yes':
#             if income <= 2000:
#                 return 55000.0
#             elif income <= 3000:
#                 return 42000.0
#             else:
#                 return 16500.0
#         else:
#             if income <= 2000:
#                 return 16500.0
#             elif income <= 3000:
#                 return 12500.0
#             else:
#                 return 5500.0
    
#     def calculate_financing_options(self, user_data: Dict) -> Dict[str, Any]:
#         """Main function to calculate all financing options - FIXED"""
        
#         # Extract user data
#         income = user_data.get('income', 0)
#         age = user_data.get('age', 35)
#         payment_system = user_data.get('payment_system', 'PRICE')
#         has_dependents = user_data.get('has_dependents', 'No')
#         down_payment = user_data.get('down_payment', 0)
#         fgts_balance = user_data.get('fgts_balance', 0)
#         has_property = user_data.get('has_property', 'No')
#         has_fgts = user_data.get('has_fgts', 'No')
        
#         # Basic calculations
#         max_term = self.calculate_max_term(age)
#         max_installment = income * 0.3  # 30% rule
        
#         # Find matching data row
#         matched_data = self.find_income_match(income)
        
#         if matched_data is None:
#             return self._create_error_response("No matching data found for your income level")
        
#         # Get subsidy - FIXED
#         subsidy = self.calculate_subsidy(has_dependents, income, matched_data)
        
#         # Get interest rate
#         interest_rate = self._get_interest_rate(matched_data)
        
#         # Get financing amounts for both systems
#         price_financing = self._get_financing_amount(matched_data, 'PRICE', max_term)
#         sac_financing = self._get_financing_amount(matched_data, 'SAC', max_term)
        
#         # Calculate monthly payments
#         price_monthly = self._calculate_monthly_payment(price_financing, max_term, interest_rate)
#         sac_monthly = self._calculate_monthly_payment(sac_financing, max_term, interest_rate)
        
#         # Calculate total property values with CORRECT subsidy
#         fgts_contribution = fgts_balance if has_fgts == 'Yes' else 0
        
#         price_property_value = price_financing + down_payment + subsidy + fgts_contribution
#         sac_property_value = sac_financing + down_payment + subsidy + fgts_contribution
        
#         # Apply maximum property limits
#         max_property_limit = self._get_max_property_limit(income, has_property)
#         price_property_value = min(price_property_value, max_property_limit)
#         sac_property_value = min(sac_property_value, max_property_limit)
        
#         # Adjust financing amounts based on property limits
#         adjusted_price_financing = price_property_value - down_payment - subsidy - fgts_contribution
#         adjusted_sac_financing = sac_property_value - down_payment - subsidy - fgts_contribution
        
#         # Recalculate monthly payments with adjusted amounts
#         adjusted_price_monthly = self._calculate_monthly_payment(adjusted_price_financing, max_term, interest_rate)
#         adjusted_sac_monthly = self._calculate_monthly_payment(adjusted_sac_financing, max_term, interest_rate)
        
#         return {
#             'max_installment': round(max_installment, 2),
#             'max_term': max_term,
#             'interest_rate': round(interest_rate, 2),
#             'subsidy_amount': round(subsidy, 2),
#             'financing_amount': round(adjusted_price_financing, 2),
#             'max_property_value': round(price_property_value, 2),
            
#             'price_financing': round(adjusted_price_financing, 2),
#             'price_monthly': round(adjusted_price_monthly, 2),
#             'price_property_value': round(price_property_value, 2),
            
#             'sac_financing': round(adjusted_sac_financing, 2),
#             'sac_monthly': round(adjusted_sac_monthly, 2),
#             'sac_property_value': round(sac_property_value, 2),
            
#             'matched_income': matched_data['Renda'],
#             'user_data': user_data
#         }
    
#     def _get_interest_rate(self, matched_row: pd.Series) -> float:
#         """Get interest rate from matched row"""
#         if 'Taxa de Juros' in matched_row and pd.notna(matched_row['Taxa de Juros']):
#             rate = matched_row['Taxa de Juros']
#             # Convert to percentage if it's decimal
#             if rate < 1:
#                 return rate * 100
#             return rate
#         return 7.66  # Default fallback
    
#     def _get_financing_amount(self, matched_row: pd.Series, payment_system: str, max_term: int) -> float:
#         """Get financing amount based on system and term"""
#         if payment_system.upper() == 'PRICE':
#             if max_term <= 360:
#                 col_name = 'Financ. 360 meses (PRICE)'
#             else:
#                 col_name = 'Financ. 420 meses (PRICE)'
#         else:  # SAC
#             if max_term <= 360:
#                 col_name = 'Financ. 360 meses (SAC)'
#             else:
#                 col_name = 'Financ. 420 meses (SAC)'
        
#         if col_name in matched_row and pd.notna(matched_row[col_name]):
#             return float(matched_row[col_name])
#         return 0.0
    
#     def _get_max_property_limit(self, income: float, has_property: str) -> float:
#         """Get maximum property value limit"""
#         if has_property == 'Yes':
#             # Lower limits if already have property
#             if income <= 4000:
#                 return 264000.0
#             else:
#                 return 350000.0
#         else:
#             # Higher limits for first-time buyers
#             if income <= 4000:
#                 return 264000.0
#             elif income <= 8000:
#                 return 350000.0
#             else:
#                 return 500000.0
    
#     def _calculate_monthly_payment(self, amount: float, term: int, annual_rate: float) -> float:
#         """Calculate monthly payment using PRICE system"""
#         if amount <= 0 or term <= 0:
#             return 0.0
        
#         monthly_rate = annual_rate / 100 / 12
        
#         if monthly_rate == 0:
#             return amount / term
        
#         # PRICE formula: PMT = P * (r * (1 + r)^n) / ((1 + r)^n - 1)
#         payment = amount * (monthly_rate * (1 + monthly_rate) ** term) / ((1 + monthly_rate) ** term - 1)
#         return round(payment, 2)
    
#     def _create_error_response(self, message: str) -> Dict[str, Any]:
#         """Create standardized error response"""
#         return {
#             'error': True,
#             'message': message,
#             'max_installment': 0,
#             'max_term': 0,
#             'interest_rate': 0,
#             'subsidy_amount': 0,
#             'financing_amount': 0,
#             'max_property_value': 0,
#             'price_financing': 0,
#             'price_monthly': 0,
#             'price_property_value': 0,
#             'sac_financing': 0,
#             'sac_monthly': 0,
#             'sac_property_value': 0
#         }

# # Test with your exact case
# if __name__ == "__main__":
#     # Mock data reader for testing
#     class MockDataReader:
#         def __init__(self):
#             self.simulador_data = pd.DataFrame({
#                 'Renda': [4000, 5000, 6000],
#                 'Taxa de Juros': [0.065, 0.0766, 0.0766],
#                 'Financ. 360 meses (PRICE)': [180489.29, 201747.14, 210096.97],
#                 'Financ. 420 meses (PRICE)': [188714.42, 208868.81, 217513.39],
#                 'Financ. 360 meses (SAC)': [139635.64, 156812.59, 163302.68],
#                 'Financ. 420 meses (SAC)': [146666.27, 163845.47, 170626.64],
#                 'Subsídio com dependente': [2201, 0, 0],
#                 'Subsídio sem dependente': [660, 0, 0],
#                 'Valor máximo do imóvel': [264000, 350000, 350000]
#             })
    
#     print("🧪 TESTING WITH YOUR EXACT INPUT:")
#     print("Income: 5000, Age: 35, No dependents, FGTS: 5000, Down: 10000, No property")
#     print("=" * 60)
    
#     data_reader = MockDataReader()
#     engine = SimulationEngine(data_reader)
    
#     test_user_data = {
#         'income': 5000,
#         'age': 35,
#         'applicant_type': 'Only me',
#         'has_fgts': 'Yes',
#         'fgts_balance': 5000,
#         'has_dependents': 'No',
#         'has_property': 'No',
#         'down_payment': 10000,
#         'payment_system': 'PRICE'
#     }
    
#     results = engine.calculate_financing_options(test_user_data)
    
#     print("✅ CORRECT RESULTS SHOULD BE:")
#     print(f"Max Installment: R$ 1,500.00")
#     print(f"Max Term: 420 months")
#     print(f"Interest Rate: 7.66%")
#     print(f"Subsidy: R$ 0.00")
#     print(f"PRICE Financing: R$ 208,868.81")
#     print(f"SAC Financing: R$ 163,845.47")
    
#     print("\n📊 ACTUAL RESULTS:")
#     for key, value in results.items():
#         if 'user_data' not in key:
#             print(f"{key}: {value}")



# # simulation_engine.py - WITH SUBSIDY FIX
# import pandas as pd
# from typing import Dict, List, Any, Optional
# import math

# class SimulationEngine:
#     def __init__(self, data_reader):
#         self.data_reader = data_reader
#         self.simulador_data = data_reader.simulador_data
        
#     def calculate_max_term(self, age: int) -> int:
#         """Calculate maximum financing term based on age"""
#         max_age = 80.5  # Maximum age limit (80 years and 6 months)
#         absolute_max_term = 420  # 35 years in months
        
#         calculated_term = (max_age - age) * 12
#         return min(int(calculated_term), absolute_max_term)
    
#     def find_income_match(self, income: float) -> Optional[pd.Series]:
#         """Find the closest income match in the simulation data"""
#         if self.simulador_data is None or self.simulador_data.empty:
#             return None
            
#         # Find the closest income that is <= user's income
#         valid_rows = self.simulador_data[self.simulador_data['Renda'] <= income]
        
#         if not valid_rows.empty:
#             # Get the highest income that is <= user's income
#             return valid_rows.iloc[valid_rows['Renda'].argmax()]
#         else:
#             # If no lower income, get the smallest available
#             return self.simulador_data.iloc[self.simulador_data['Renda'].argmin()]
    
#     # def calculate_subsidy(self, has_dependents: str, income: float, matched_row: pd.Series) -> float:
#     #     """Calculate subsidy based on dependents and income level - FIXED"""
        
#     #     # Check if income is above subsidy threshold (R$ 4400)
#     #     if income >= 4400:
#     #         return 0.0  # No subsidy for incomes >= 4400
        
#     #     if has_dependents == 'Yes':
#     #         subsidy_col = 'Subsídio com dependente'
#     #     else:
#     #         subsidy_col = 'Subsídio sem dependente'
        
#     #     # Get subsidy from the matched row if available
#     #     if (subsidy_col in matched_row and 
#     #         pd.notna(matched_row[subsidy_col]) and 
#     #         matched_row[subsidy_col] != '-' and
#     #         matched_row[subsidy_col] != ''):
            
#     #         subsidy_value = matched_row[subsidy_col]
#     #         # Handle cases where subsidy might be string or numeric
#     #         try:
#     #             return float(subsidy_value)
#     #         except (ValueError, TypeError):
#     #             return 0.0
        
#     #     # Fallback calculation if not in table
#     #     if has_dependents == 'Yes':
#     #         if income <= 2000:
#     #             return 55000.0
#     #         elif income <= 3000:
#     #             return 42000.0
#     #         else:
#     #             return 16500.0
#     #     else:
#     #         if income <= 2000:
#     #             return 16500.0
#     #         elif income <= 3000:
#     #             return 12500.0
#     #         else:
#     #             return 5500.0
#     def calculate_subsidy(self, has_dependents: str, income: float, matched_row: pd.Series) -> float:
#       """Calculate subsidy based on dependents and income level - HARDCODED FIX"""
    
#     # HARDCODED: No subsidy for income >= 4400.01
#       if income >= 4400.01:
#         return 0.0
    
#     # For incomes below 4400.01, check the table
#       if has_dependents == 'Yes':
#         subsidy_col = 'Subsídio com dependente'
#       else:
#         subsidy_col = 'Subsídio sem dependente'
    
#     # Get subsidy from the matched row if available
#       if (subsidy_col in matched_row and 
#         pd.notna(matched_row[subsidy_col]) and 
#         matched_row[subsidy_col] != '-' and
#         matched_row[subsidy_col] != ''):
        
#         subsidy_value = matched_row[subsidy_col]
#         try:
#             return float(subsidy_value)
#         except (ValueError, TypeError):
#             return 0.0
    
#       return 0.0  # Default to no subsidy if not found
    
#     def calculate_financing_options(self, user_data: Dict) -> Dict[str, Any]:
#         """Main function to calculate all financing options"""
        
#         # Extract user data
#         income = user_data.get('income', 0)
#         age = user_data.get('age', 35)
#         payment_system = user_data.get('payment_system', 'PRICE')
#         has_dependents = user_data.get('has_dependents', 'No')
#         down_payment = user_data.get('down_payment', 0)
#         fgts_balance = user_data.get('fgts_balance', 0)
#         has_property = user_data.get('has_property', 'No')
#         has_fgts = user_data.get('has_fgts', 'No')
        
#         # Basic calculations
#         max_term = self.calculate_max_term(age)
#         max_installment = income * 0.3  # 30% rule
        
#         # Find matching data row
#         matched_data = self.find_income_match(income)
        
#         if matched_data is None:
#             return self._create_error_response("No matching data found for your income level")
        
#         # Get subsidy - FIXED
#         subsidy = self.calculate_subsidy(has_dependents, income, matched_data)
        
#         # Get interest rate
#         interest_rate = self._get_interest_rate(matched_data)
        
#         # Get financing amounts for both systems
#         price_financing = self._get_financing_amount(matched_data, 'PRICE', max_term)
#         sac_financing = self._get_financing_amount(matched_data, 'SAC', max_term)
        
#         # Calculate monthly payments
#         price_monthly = self._calculate_monthly_payment(price_financing, max_term, interest_rate)
#         sac_monthly = self._calculate_monthly_payment(sac_financing, max_term, interest_rate)
        
#         # Calculate total property values with CORRECT subsidy
#         fgts_contribution = fgts_balance if has_fgts == 'Yes' else 0
        
#         price_property_value = price_financing + down_payment + subsidy + fgts_contribution
#         sac_property_value = sac_financing + down_payment + subsidy + fgts_contribution
        
#         # Apply maximum property limits
#         max_property_limit = self._get_max_property_limit(income, has_property)
#         price_property_value = min(price_property_value, max_property_limit)
#         sac_property_value = min(sac_property_value, max_property_limit)
        
#         # Adjust financing amounts based on property limits
#         adjusted_price_financing = price_property_value - down_payment - subsidy - fgts_contribution
#         adjusted_sac_financing = sac_property_value - down_payment - subsidy - fgts_contribution
        
#         # Recalculate monthly payments with adjusted amounts
#         adjusted_price_monthly = self._calculate_monthly_payment(adjusted_price_financing, max_term, interest_rate)
#         adjusted_sac_monthly = self._calculate_monthly_payment(adjusted_sac_financing, max_term, interest_rate)
        
#         return {
#             'max_installment': round(max_installment, 2),
#             'max_term': max_term,
#             'interest_rate': round(interest_rate, 2),
#             'subsidy_amount': round(subsidy, 2),
#             'financing_amount': round(adjusted_price_financing, 2),
#             'max_property_value': round(price_property_value, 2),
            
#             'price_financing': round(adjusted_price_financing, 2),
#             'price_monthly': round(adjusted_price_monthly, 2),
#             'price_property_value': round(price_property_value, 2),
            
#             'sac_financing': round(adjusted_sac_financing, 2),
#             'sac_monthly': round(adjusted_sac_monthly, 2),
#             'sac_property_value': round(sac_property_value, 2),
            
#             'matched_income': matched_data['Renda'],
#             'user_data': user_data
#         }
    
#     def _get_interest_rate(self, matched_row: pd.Series) -> float:
#         """Get interest rate from matched row"""
#         if 'Taxa de Juros' in matched_row and pd.notna(matched_row['Taxa de Juros']):
#             rate = matched_row['Taxa de Juros']
#             # Convert to percentage if it's decimal
#             if rate < 1:
#                 return rate * 100
#             return rate
#         return 7.66  # Default fallback
    
#     def _get_financing_amount(self, matched_row: pd.Series, payment_system: str, max_term: int) -> float:
#         """Get financing amount based on system and term"""
#         if payment_system.upper() == 'PRICE':
#             if max_term <= 360:
#                 col_name = 'Financ. 360 meses (PRICE)'
#             else:
#                 col_name = 'Financ. 420 meses (PRICE)'
#         else:  # SAC
#             if max_term <= 360:
#                 col_name = 'Financ. 360 meses (SAC)'
#             else:
#                 col_name = 'Financ. 420 meses (SAC)'
        
#         if col_name in matched_row and pd.notna(matched_row[col_name]):
#             return float(matched_row[col_name])
#         return 0.0
    
#     def _get_max_property_limit(self, income: float, has_property: str) -> float:
#         """Get maximum property value limit"""
#         if has_property == 'Yes':
#             # Lower limits if already have property
#             if income <= 4000:
#                 return 264000.0
#             else:
#                 return 350000.0
#         else:
#             # Higher limits for first-time buyers
#             if income <= 4000:
#                 return 264000.0
#             elif income <= 8000:
#                 return 350000.0
#             else:
#                 return 500000.0
    
#     def _calculate_monthly_payment(self, amount: float, term: int, annual_rate: float) -> float:
#         """Calculate monthly payment using PRICE system"""
#         if amount <= 0 or term <= 0:
#             return 0.0
        
#         monthly_rate = annual_rate / 100 / 12
        
#         if monthly_rate == 0:
#             return amount / term
        
#         # PRICE formula: PMT = P * (r * (1 + r)^n) / ((1 + r)^n - 1)
#         payment = amount * (monthly_rate * (1 + monthly_rate) ** term) / ((1 + monthly_rate) ** term - 1)
#         return round(payment, 2)
    
#     def _create_error_response(self, message: str) -> Dict[str, Any]:
#         """Create standardized error response"""
#         return {
#             'error': True,
#             'message': message,
#             'max_installment': 0,
#             'max_term': 0,
#             'interest_rate': 0,
#             'subsidy_amount': 0,
#             'financing_amount': 0,
#             'max_property_value': 0,
#             'price_financing': 0,
#             'price_monthly': 0,
#             'price_property_value': 0,
#             'sac_financing': 0,
#             'sac_monthly': 0,
#             'sac_property_value': 0
#         }



# simulation_engine.py
import pandas as pd
from typing import Dict, List, Any, Optional
import math

class SimulationEngine:
    def __init__(self, data_reader):
        self.data_reader = data_reader
        self.simulador_data = data_reader.simulador_data
        
    def calculate_max_term(self, age: int) -> int:
        """Calculate maximum financing term based on age"""
        max_age = 80.5  # Maximum age limit (80 years and 6 months)
        absolute_max_term = 420  # 35 years in months
        
        calculated_term = (max_age - age) * 12
        return min(int(calculated_term), absolute_max_term)
    
    def find_income_match(self, income: float) -> Optional[pd.Series]:
        """Find the closest income match in the simulation data"""
        if self.simulador_data is None or self.simulador_data.empty:
            return None
            
        # Find the closest income that is <= user's income
        valid_rows = self.simulador_data[self.simulador_data['Renda'] <= income]
        
        if not valid_rows.empty:
            # Get the highest income that is <= user's income
            return valid_rows.iloc[valid_rows['Renda'].argmax()]
        else:
            # If no lower income, get the smallest available
            return self.simulador_data.iloc[self.simulador_data['Renda'].argmin()]
    
    def calculate_subsidy(self, has_dependents: str, income: float, matched_row: pd.Series) -> float:
        """Calculate subsidy based on dependents and income level - FIXED"""
        
        # HARDCODED: No subsidy for income >= 4400.01
        if income >= 4400.01:
            return 0.0
        
        if has_dependents == 'Yes':
            subsidy_col = 'Subsídio com dependente'
        else:
            subsidy_col = 'Subsídio sem dependente'
        
        # Get subsidy from the matched row if available
        if (subsidy_col in matched_row and 
            pd.notna(matched_row[subsidy_col]) and 
            matched_row[subsidy_col] != '-' and
            matched_row[subsidy_col] != ''):
            
            subsidy_value = matched_row[subsidy_col]
            try:
                return float(subsidy_value)
            except (ValueError, TypeError):
                return 0.0
        
        return 0.0  # Default to no subsidy if not found
    
    def calculate_financing_options(self, user_data: Dict) -> Dict[str, Any]:
        """Main function to calculate all financing options"""
        
        # Extract user data
        income = user_data.get('income', 0)
        age = user_data.get('age', 35)
        payment_system = user_data.get('payment_system', 'PRICE')
        has_dependents = user_data.get('has_dependents', 'No')
        down_payment = user_data.get('down_payment', 0)
        fgts_balance = user_data.get('fgts_balance', 0)
        has_property = user_data.get('has_property', 'No')
        has_fgts = user_data.get('has_fgts', 'No')
        
        # Basic calculations
        max_term = self.calculate_max_term(age)
        max_installment = income * 0.3  # 30% rule
        
        # Find matching data row
        matched_data = self.find_income_match(income)
        
        if matched_data is None:
            return self._create_error_response("No matching data found for your income level")
        
        # Get subsidy - FIXED
        subsidy = self.calculate_subsidy(has_dependents, income, matched_data)
        
        # Get interest rate
        interest_rate = self._get_interest_rate(matched_data)
        
        # Get financing amounts for both systems
        price_financing = self._get_financing_amount(matched_data, 'PRICE', max_term)
        sac_financing = self._get_financing_amount(matched_data, 'SAC', max_term)
        
        # Calculate monthly payments
        price_monthly = self._calculate_monthly_payment(price_financing, max_term, interest_rate)
        sac_monthly = self._calculate_monthly_payment(sac_financing, max_term, interest_rate)
        
        # Calculate total property values with CORRECT subsidy
        fgts_contribution = fgts_balance if has_fgts == 'Yes' else 0
        
        price_property_value = price_financing + down_payment + subsidy + fgts_contribution
        sac_property_value = sac_financing + down_payment + subsidy + fgts_contribution
        
        # Apply maximum property limits
        max_property_limit = self._get_max_property_limit(income, has_property)
        price_property_value = min(price_property_value, max_property_limit)
        sac_property_value = min(sac_property_value, max_property_limit)
        
        # Adjust financing amounts based on property limits
        adjusted_price_financing = price_property_value - down_payment - subsidy - fgts_contribution
        adjusted_sac_financing = sac_property_value - down_payment - subsidy - fgts_contribution
        
        # Recalculate monthly payments with adjusted amounts
        adjusted_price_monthly = self._calculate_monthly_payment(adjusted_price_financing, max_term, interest_rate)
        adjusted_sac_monthly = self._calculate_monthly_payment(adjusted_sac_financing, max_term, interest_rate)
        
        return {
            'max_installment': round(max_installment, 2),
            'max_term': max_term,
            'interest_rate': round(interest_rate, 2),
            'subsidy_amount': round(subsidy, 2),
            'financing_amount': round(adjusted_price_financing, 2),
            'max_property_value': round(price_property_value, 2),
            
            'price_financing': round(adjusted_price_financing, 2),
            'price_monthly': round(adjusted_price_monthly, 2),
            'price_property_value': round(price_property_value, 2),
            
            'sac_financing': round(adjusted_sac_financing, 2),
            'sac_monthly': round(adjusted_sac_monthly, 2),
            'sac_property_value': round(sac_property_value, 2),
            
            'matched_income': matched_data['Renda'],
            'user_data': user_data
        }
    
    def _get_interest_rate(self, matched_row: pd.Series) -> float:
        """Get interest rate from matched row"""
        if 'Taxa de Juros' in matched_row and pd.notna(matched_row['Taxa de Juros']):
            rate = matched_row['Taxa de Juros']
            # Convert to percentage if it's decimal
            if rate < 1:
                return rate * 100
            return rate
        return 7.66  # Default fallback
    
    def _get_financing_amount(self, matched_row: pd.Series, payment_system: str, max_term: int) -> float:
        """Get financing amount based on system and term"""
        if payment_system.upper() == 'PRICE':
            if max_term <= 360:
                col_name = 'Financ. 360 meses (PRICE)'
            else:
                col_name = 'Financ. 420 meses (PRICE)'
        else:  # SAC
            if max_term <= 360:
                col_name = 'Financ. 360 meses (SAC)'
            else:
                col_name = 'Financ. 420 meses (SAC)'
        
        if col_name in matched_row and pd.notna(matched_row[col_name]):
            return float(matched_row[col_name])
        return 0.0
    
    def _get_max_property_limit(self, income: float, has_property: str) -> float:
        """Get maximum property value limit"""
        if has_property == 'Yes':
            # Lower limits if already have property
            if income <= 4000:
                return 264000.0
            else:
                return 350000.0
        else:
            # Higher limits for first-time buyers
            if income <= 4000:
                return 264000.0
            elif income <= 8000:
                return 350000.0
            else:
                return 500000.0
    
    def _calculate_monthly_payment(self, amount: float, term: int, annual_rate: float) -> float:
        """Calculate monthly payment using PRICE system"""
        if amount <= 0 or term <= 0:
            return 0.0
        
        monthly_rate = annual_rate / 100 / 12
        
        if monthly_rate == 0:
            return amount / term
        
        # PRICE formula: PMT = P * (r * (1 + r)^n) / ((1 + r)^n - 1)
        payment = amount * (monthly_rate * (1 + monthly_rate) ** term) / ((1 + monthly_rate) ** term - 1)
        return round(payment, 2)
    
    def _create_error_response(self, message: str) -> Dict[str, Any]:
        """Create standardized error response"""
        return {
            'error': True,
            'message': message,
            'max_installment': 0,
            'max_term': 0,
            'interest_rate': 0,
            'subsidy_amount': 0,
            'financing_amount': 0,
            'max_property_value': 0,
            'price_financing': 0,
            'price_monthly': 0,
            'price_property_value': 0,
            'sac_financing': 0,
            'sac_monthly': 0,
            'sac_property_value': 0
        }