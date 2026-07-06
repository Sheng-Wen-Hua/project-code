// entry/src/main/ets/pages/ExpensePage.ets
import router from '@ohos.router';
import { CalculatorDialog } from '../pages2/components/CalculatorDialog';
import { RecordManager, RecordParams } from '../pages2/model/RecordModel'; // 导入数据管理

@Entry
@Component
struct ExpensePage {
  @State amount: string = '0';
  @State isCalculatorVisible: boolean = false;
  @State selectedCategory: string = '购物'; // 支出默认分类

  // 保存支出数据并退出
  saveAndExit() {
    // 保存有效数据（金额非0时）
    if (this.amount && this.amount !== '0') {
      const expenseRecord: RecordParams = {
        amount: this.amount,
        category: this.selectedCategory,
        type: '支出', // 明确标记为支出
        date: new Date() // 添加日期字段
      };
      RecordManager.addRecord(expenseRecord); // 调用保存方法
    }
    // 跳转到主页面
    router.pushUrl({ url: 'pages2/BasePage' });
  }

  build() {
    // 根组件：垂直排列（退出按钮 → 主内容）
    Column({ space: 20 }) {
      // 1. 退出按钮（页面最顶部）
      Button('退出')
        .fontSize(16)
        .backgroundColor('#FF3830') // 支出页面用红色区分
        .fontColor(Color.White)
        .width(100)
        .height(40)
        .onClick(() => this.saveAndExit()) // 绑定保存+退出逻辑

      // 2. 输入支出金额按钮
      Button('输入支出金额')
        .onClick(() => {
          this.isCalculatorVisible = true;
        })
        .width(200)
        .height(50)
        .backgroundColor('#FF3830')
        .fontColor(Color.White)

      // 3. 金额和状态显示
      Text(`支出金额: ${this.amount}`)
        .fontSize(18)
        .fontColor('#FF3830')

      Text(`计算器状态: ${this.isCalculatorVisible ? '显示' : '隐藏'}`)
        .fontSize(16)

      // 4. 计算器弹窗（显示时渲染）
      if (this.isCalculatorVisible) {
        CalculatorDialog({
          isVisible: $isCalculatorVisible,
          amount: $amount,
          category: this.selectedCategory,
          type: '支出' // 传入支出类型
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