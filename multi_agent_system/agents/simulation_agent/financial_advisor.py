
# # financial_advisor.py
# from typing import Dict
# from simulation_engine import SimulationEngine
# from typing import Dict, Any, List
# import pandas as pd

# class FinancialAdvisor:
#     def __init__(self, data_reader):
#         self.simulation_engine = SimulationEngine(data_reader)
    
#     def generate_complete_analysis(self, user_data: Dict) -> Dict[str, Any]:
#         """Generate complete analysis using simulation engine"""
#         try:
#             results = self.simulation_engine.calculate_financing_options(user_data)
            
#             if results.get('error'):
#                 return results
            
#             # Add scenarios and recommendations
#             results['scenarios'] = self._generate_scenarios(results, user_data)
#             results['recommendations'] = self._generate_recommendations(user_data, results)
            
#             return results
            
#         except Exception as e:
#             return self._create_error_response(f"Analysis error: {str(e)}")
    
#     def _generate_scenarios(self, base_results: Dict, user_data: Dict) -> List[Dict]:
#         """Generate multiple financing scenarios"""
#         scenarios = []
        
#         # Scenario 1: Maximum financing (PRICE)
#         scenarios.append({
#             'name': 'PRICE - Maximum Financing',
#             'description': 'Fixed monthly payments (PRICE system)',
#             'financing_amount': base_results['price_financing'],
#             'term': base_results['max_term'],
#             'monthly_payment': base_results['price_monthly'],
#             'property_value': base_results['price_property_value'],
#             'system': 'PRICE'
#         })
        
#         # Scenario 2: SAC system
#         scenarios.append({
#             'name': 'SAC - Decreasing Payments',
#             'description': 'Decreasing monthly payments (SAC system)',
#             'financing_amount': base_results['sac_financing'],
#             'term': base_results['max_term'],
#             'monthly_payment': base_results['sac_monthly'],
#             'property_value': base_results['sac_property_value'],
#             'system': 'SAC'
#         })
        
#         return scenarios
    
#     def _generate_recommendations(self, user_data: Dict, results: Dict) -> List[str]:
#         """Generate personalized recommendations"""
#         recommendations = []
        
#         age = int(user_data.get('age', 35))
#         income = float(user_data.get('income', 0))
        
#         # Payment affordability
#         price_ratio = results['price_monthly'] / results['max_installment']
#         sac_ratio = results['sac_monthly'] / results['max_installment']
        
#         if price_ratio > 0.9 or sac_ratio > 0.9:
#             recommendations.append("Your payments are very close to the maximum allowed. Consider a smaller property.")
#         elif price_ratio < 0.6 and sac_ratio < 0.6:
#             recommendations.append("You have good payment capacity. You could consider a larger property.")
        
#         # Age-based recommendations
#         if age > 50:
#             recommendations.append("Consider shorter loan terms due to your age")
#         elif age < 30:
#             recommendations.append("You have many working years ahead - longer terms are suitable")
        
#         # System recommendation
#         if results['price_monthly'] < results['sac_monthly']:
#             recommendations.append("PRICE system offers lower initial payments")
#         else:
#             recommendations.append("SAC system offers lower total interest paid")
        
#         return recommendations
    
#     def format_results_for_display(self, results: Dict) -> str:
#         """Format results for clean display with proper layout"""
#         if results.get('error'):
#             return f"❌ Error: {results['message']}"
        
#         output = []
#         output.append("🏠 CEF FINANCING SIMULATION RESULTS")
#         output.append("=" * 60)
        
#         # Core summary
#         output.append("\n📊 FINANCING SUMMARY:")
#         output.append(f"  • Maximum installment: R$ {results['max_installment']:,.2f}")
#         output.append(f"  • Maximum term allowed: {results['max_term']} months ({results['max_term']//12} years)")
#         output.append(f"  • Annual interest rate: {results['interest_rate']}%")
#         output.append(f"  • Subsidy: R$ {results['subsidy']:,.2f}")
        
#         # PRICE system details
#         output.append("\n💳 PRICE SYSTEM (Fixed Payments):")
#         output.append(f"  • Maximum financing: R$ {results['price_financing']:,.2f}")
#         output.append(f"  • Monthly payment: R$ {results['price_monthly']:,.2f}")
#         output.append(f"  • Maximum property value: R$ {results['price_property_value']:,.2f}")
        
#         # SAC system details  
#         output.append("\n📉 SAC SYSTEM (Decreasing Payments):")
#         output.append(f"  • Maximum financing: R$ {results['sac_financing']:,.2f}")
#         output.append(f"  • Monthly payment: R$ {results['sac_monthly']:,.2f}")
#         output.append(f"  • Maximum property value: R$ {results['sac_property_value']:,.2f}")
        
#         # Recommendations
#         if results.get('recommendations'):
#             output.append("\n💡 RECOMMENDATIONS:")
#             for rec in results['recommendations'][:3]:
#                 output.append(f"  • {rec}")
        
#         output.append("\n" + "=" * 60)
#         output.append("Note: Based on CEF financing tables and your profile")
        
#         return "\n".join(output)
    
#     def _create_error_response(self, message: str) -> Dict[str, Any]:
#         return {
#             'error': True,
#             'message': message,
#             'max_installment': 0,
#             'max_term': 0,
#             'interest_rate': 0,
#             'subsidy': 0,
#             'price_financing': 0,
#             'price_monthly': 0,
#             'price_property_value': 0,
#             'sac_financing': 0,
#             'sac_monthly': 0,
#             'sac_property_value': 0
#         }

# # Keep the EnhancedFinancialAdvisor class as alias for compatibility
# EnhancedFinancialAdvisor = FinancialAdvisor



# # financial_advisor.py
# from typing import Dict
# from simulation_engine import SimulationEngine
# from typing import Dict, Any, List
# import pandas as pd

# class FinancialAdvisor:
#     def __init__(self, data_reader):
#         self.simulation_engine = SimulationEngine(data_reader)
    
#     def generate_complete_analysis(self, user_data: Dict) -> Dict[str, Any]:
#         """Generate complete analysis using simulation engine"""
#         try:
#             results = self.simulation_engine.calculate_financing_options(user_data)
            
#             if results.get('error'):
#                 return results
            
#             # Add scenarios and recommendations
#             results['scenarios'] = self._generate_scenarios(results, user_data)
#             results['recommendations'] = self._generate_recommendations(user_data, results)
            
#             return results
            
#         except Exception as e:
#             return self._create_error_response(f"Erro de análise: {str(e)}")
    
#     def _generate_scenarios(self, base_results: Dict, user_data: Dict) -> List[Dict]:
#         """Generate multiple financing scenarios"""
#         scenarios = []
        
#         # Scenario 1: Maximum financing (PRICE)
#         scenarios.append({
#             'name': 'PRICE - Financiamento Máximo',
#             'description': 'Parcelas mensais fixas (sistema PRICE)',
#             'financing_amount': base_results['price_financing'],
#             'term': base_results['max_term'],
#             'monthly_payment': base_results['price_monthly'],
#             'property_value': base_results['price_property_value'],
#             'system': 'PRICE'
#         })
        
#         # Scenario 2: SAC system
#         scenarios.append({
#             'name': 'SAC - Parcelas Decrescentes',
#             'description': 'Parcelas mensais decrescentes (sistema SAC)',
#             'financing_amount': base_results['sac_financing'],
#             'term': base_results['max_term'],
#             'monthly_payment': base_results['sac_monthly'],
#             'property_value': base_results['sac_property_value'],
#             'system': 'SAC'
#         })
        
#         return scenarios
    
#     def _generate_recommendations(self, user_data: Dict, results: Dict) -> List[str]:
#         """Generate personalized recommendations in Portuguese"""
#         recommendations = []
        
#         age = int(user_data.get('age', 35))
#         income = float(user_data.get('income', 0))
        
#         # Payment affordability
#         price_ratio = results['price_monthly'] / results['max_installment']
#         sac_ratio = results['sac_monthly'] / results['max_installment']
        
#         if price_ratio > 0.9 or sac_ratio > 0.9:
#             recommendations.append("Suas parcelas estão muito próximas do máximo permitido. Considere um imóvel menor.")
#         elif price_ratio < 0.6 and sac_ratio < 0.6:
#             recommendations.append("Você tem boa capacidade de pagamento. Pode considerar um imóvel maior.")
        
#         # Age-based recommendations
#         if age > 50:
#             recommendations.append("Considere prazos de empréstimo mais curtos devido à sua idade")
#         elif age < 30:
#             recommendations.append("Você tem muitos anos de trabalho pela frente - prazos mais longos são adequados")
        
#         # System recommendation
#         if results['price_monthly'] < results['sac_monthly']:
#             recommendations.append("O sistema PRICE oferece parcelas iniciais mais baixas")
#         else:
#             recommendations.append("O sistema SAC oferece menor juro total pago")
        
#         return recommendations
    
#     def format_results_for_display(self, results: Dict) -> str:
#         """Format results for clean display with proper layout in Portuguese"""
#         if results.get('error'):
#             return f"❌ Erro: {results['message']}"
        
#         output = []
#         output.append("🏠 RESULTADOS DA SIMULAÇÃO DE FINANCIAMENTO CEF")
#         output.append("=" * 60)
        
#         # Core summary
#         output.append("\n📊 RESUMO DO FINANCIAMENTO:")
#         output.append(f"  • Parcela máxima: R$ {results['max_installment']:,.2f}")
#         output.append(f"  • Prazo máximo permitido: {results['max_term']} meses ({results['max_term']//12} anos)")
#         output.append(f"  • Taxa de juros anual: {results['interest_rate']}%")
#         output.append(f"  • Subsídio: R$ {results['subsidy']:,.2f}")
        
#         # PRICE system details
#         output.append("\n💳 SISTEMA PRICE (Parcelas Fixas):")
#         output.append(f"  • Valor máximo financiado: R$ {results['price_financing']:,.2f}")
#         output.append(f"  • Parcela mensal: R$ {results['price_monthly']:,.2f}")
#         output.append(f"  • Valor máximo do imóvel: R$ {results['price_property_value']:,.2f}")
        
#         # SAC system details  
#         output.append("\n📉 SISTEMA SAC (Parcelas Decrescentes):")
#         output.append(f"  • Valor máximo financiado: R$ {results['sac_financing']:,.2f}")
#         output.append(f"  • Parcela mensal: R$ {results['sac_monthly']:,.2f}")
#         output.append(f"  • Valor máximo do imóvel: R$ {results['sac_property_value']:,.2f}")
        
#         # Recommendations
#         if results.get('recommendations'):
#             output.append("\n💡 RECOMENDAÇÕES:")
#             for rec in results['recommendations'][:3]:
#                 output.append(f"  • {rec}")
        
#         output.append("\n" + "=" * 60)
#         output.append("Nota: Baseado nas tabelas de financiamento da CEF e seu perfil")
        
#         return "\n".join(output)
    
#     def _create_error_response(self, message: str) -> Dict[str, Any]:
#         return {
#             'error': True,
#             'message': message,
#             'max_installment': 0,
#             'max_term': 0,
#             'interest_rate': 0,
#             'subsidy': 0,
#             'price_financing': 0,
#             'price_monthly': 0,
#             'price_property_value': 0,
#             'sac_financing': 0,
#             'sac_monthly': 0,
#             'sac_property_value': 0
#         }

# # Keep the EnhancedFinancialAdvisor class as alias for compatibility
# EnhancedFinancialAdvisor = 



# financial_advisor.py
from typing import Dict, Any, List
from multi_agent_system.agents.simulation_agent.simulation_engine import SimulationEngine
import pandas as pd

class FinancialAdvisor:
    def __init__(self, data_reader):
        self.simulation_engine = SimulationEngine(data_reader)
    
    def generate_complete_analysis(self, user_data: Dict) -> Dict[str, Any]:
        """Generate complete analysis using simulation engine"""
        try:
            results = self.simulation_engine.calculate_financing_options(user_data)
            
            if results.get('error'):
                return results
            
            # Add scenarios and recommendations
            results['scenarios'] = self._generate_scenarios(results, user_data)
            results['recommendations'] = self._generate_recommendations(user_data, results)
            
            return results
            
        except Exception as e:
            return self._create_error_response(f"Analysis error: {str(e)}")
    
    def _generate_scenarios(self, base_results: Dict, user_data: Dict) -> List[Dict]:
        """Generate multiple financing scenarios"""
        scenarios = []
        
        # Scenario 1: Maximum financing (PRICE)
        scenarios.append({
            'name': 'PRICE - Maximum Financing',
            'description': 'Fixed monthly payments (PRICE system)',
            'financing_amount': base_results['price_financing'],
            'term': base_results['max_term'],
            'monthly_payment': base_results['price_monthly'],
            'property_value': base_results['price_property_value'],
            'system': 'PRICE'
        })
        
        # Scenario 2: SAC system
        scenarios.append({
            'name': 'SAC - Decreasing Payments',
            'description': 'Decreasing monthly payments (SAC system)',
            'financing_amount': base_results['sac_financing'],
            'term': base_results['max_term'],
            'monthly_payment': base_results['sac_monthly'],
            'property_value': base_results['sac_property_value'],
            'system': 'SAC'
        })
        
        return scenarios
    
    def _generate_recommendations(self, user_data: Dict, results: Dict) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []
        
        age = int(user_data.get('age', 35))
        income = float(user_data.get('income', 0))
        
        # Payment affordability
        price_ratio = results['price_monthly'] / results['max_installment']
        sac_ratio = results['sac_monthly'] / results['max_installment']
        
        if price_ratio > 0.9 or sac_ratio > 0.9:
            recommendations.append("Your payments are very close to the maximum allowed. Consider a smaller property.")
        elif price_ratio < 0.6 and sac_ratio < 0.6:
            recommendations.append("You have good payment capacity. You could consider a larger property.")
        
        # Age-based recommendations
        if age > 50:
            recommendations.append("Consider shorter loan terms due to your age")
        elif age < 30:
            recommendations.append("You have many working years ahead - longer terms are suitable")
        
        # System recommendation
        if results['price_monthly'] < results['sac_monthly']:
            recommendations.append("PRICE system offers lower initial payments")
        else:
            recommendations.append("SAC system offers lower total interest paid")
        
        return recommendations
    
    def format_results_for_display(self, results: Dict) -> str:
        """Format results for clean display with proper layout"""
        if results.get('error'):
            return f"Error: {results['message']}"
        
        output = []
        output.append("CEF FINANCING SIMULATION RESULTS")
        output.append("=" * 60)
        
        # Core summary
        output.append("\nFINANCING SUMMARY:")
        output.append(f"  • Maximum installment: R$ {results['max_installment']:,.2f}")
        output.append(f"  • Maximum term allowed: {results['max_term']} months ({results['max_term']//12} years)")
        output.append(f"  • Annual interest rate: {results['interest_rate']}%")
        output.append(f"  • Subsidy: R$ {results['subsidy_amount']:,.2f}")
        
        # PRICE system details
        output.append("\nPRICE SYSTEM (Fixed Payments):")
        output.append(f"  • Maximum financing: R$ {results['price_financing']:,.2f}")
        output.append(f"  • Monthly payment: R$ {results['price_monthly']:,.2f}")
        output.append(f"  • Maximum property value: R$ {results['price_property_value']:,.2f}")
        
        # SAC system details  
        output.append("\nSAC SYSTEM (Decreasing Payments):")
        output.append(f"  • Maximum financing: R$ {results['sac_financing']:,.2f}")
        output.append(f"  • Monthly payment: R$ {results['sac_monthly']:,.2f}")
        output.append(f"  • Maximum property value: R$ {results['sac_property_value']:,.2f}")
        
        # Recommendations
        if results.get('recommendations'):
            output.append("\nRECOMMENDATIONS:")
            for rec in results['recommendations'][:3]:
                output.append(f"  • {rec}")
        
        output.append("\n" + "=" * 60)
        output.append("Note: Based on CEF financing tables and your profile")
        
        return "\n".join(output)
    
    def _create_error_response(self, message: str) -> Dict[str, Any]:
        return {
            'error': True,
            'message': message,
            'max_installment': 0,
            'max_term': 0,
            'interest_rate': 0,
            'subsidy_amount': 0,
            'price_financing': 0,
            'price_monthly': 0,
            'price_property_value': 0,
            'sac_financing': 0,
            'sac_monthly': 0,
            'sac_property_value': 0
        }

# Keep the EnhancedFinancialAdvisor class as alias for compatibility
EnhancedFinancialAdvisor = FinancialAdvisor