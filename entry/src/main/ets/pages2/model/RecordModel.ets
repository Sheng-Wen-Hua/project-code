// RecordModel.ets
import { CalcResult } from './CalculatorModel';

export interface Record extends CalcResult {
  id: string;
  date: Date;
}
//记录的参数类型
export interface RecordParams {
  amount: string;
  category: string;
  type: string;
  date: Date;
}
//存储所有记录
export class RecordManager {
  // 静态属性，存储所有记录
  private static records: Record[] = [];

  // 增加记录
  static addRecord(record: RecordParams): void {
    const newRecord: Record = {
      amount: record.amount,
      category: record.category,
      type: record.type,
      id: Date.now().toString(),
      date: new Date()
    };
    RecordManager.records.unshift(newRecord);
  }
//获取记录
  static getRecords(): Record[] {
    return Array.from(RecordManager.records);
  }
//计算总收入
  static getTotalIncome(): number {
    return RecordManager.records
      .filter(item => item.type === '收入')
      .reduce((sum, item) => sum + parseFloat(item.amount), 0);
  }
//计算总支出
  static getTotalExpense(): number {
    return RecordManager.records
      .filter(item => item.type === '支出')
      .reduce((sum, item) => sum + parseFloat(item.amount), 0);
  }
}