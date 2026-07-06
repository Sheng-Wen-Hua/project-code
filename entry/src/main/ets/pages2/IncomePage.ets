// entry/src/main/ets/pages2/IncomePage.ets
import router from '@ohos.router';
import { CalculatorDialog } from '../pages2/components/CalculatorDialog';
import { RecordManager, RecordParams } from '../pages2/model/RecordModel';

@Entry
@Component
struct IncomePage {
  @State amount: string = '0';
  @State isCalculatorVisible: boolean = false;//是否显示弹窗
  @State selectedCategory: string = '工资';//默认

  // 保存收入数据并退出
  saveAndExit() {
    if (this.amount && this.amount !== '0') {
     //构造收入记录参数
      const incomeRecord: RecordParams = {
        amount: this.amount,
        category: this.selectedCategory,
        type: '收入',
        date: new Date() // 补充了date字段
      };
      RecordManager.addRecord(incomeRecord);//调用数据管理类，保存数据
    }
    router.pushUrl({ url: 'pages2/BasePage' });
  }

  build() {
    Column({ space: 20 }) {
      Button('退出')
        .fontSize(16)
        .backgroundColor('#34C759')
        .fontColor(Color.White)
        .width(100)
        .height(40)
        .onClick(() => this.saveAndExit())

      Button('输入收入金额')
        .onClick(() => {
          this.isCalculatorVisible = true;
        })
        .width(200)
        .height(50)
        .backgroundColor('#34C759')
        .fontColor(Color.White)

      Text(`收入金额: ${this.amount}`)
        .fontSize(18)
        .fontColor('#34C759')

      Text(`计算器状态: ${this.isCalculatorVisible ? '显示' : '隐藏'}`)
        .fontSize(16)

      if (this.isCalculatorVisible) {
        CalculatorDialog({
          isVisible: $isCalculatorVisible,
          amount: $amount,
          category: this.selectedCategory,
          type: '收入'
        })
          .width('100%')
          .height('60%')
      }
    }
    .padding(20)
    .width('100%')
    .height('100%')
  }
}
