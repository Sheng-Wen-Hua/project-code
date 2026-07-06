// entry/src/main/ets/model/CalculatorModel.ets
export interface CalcResult {
  amount: string;
  category: string;
  type: string;
}

export interface CalculatorOperation {
  operator: string;
  value: number;
}