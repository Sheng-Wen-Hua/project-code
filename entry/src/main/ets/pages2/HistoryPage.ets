// entry/src/main/ets/pages/HistoryPage.ets
import router from '@ohos.router'; // 导入路由模块
import { RecordManager, Record } from '../pages2/model/RecordModel';


@Entry
@Component
struct HistoryPage {
  @State records: Record[] = [];
  @State totalIncome: number = 0;
  @State totalExpense: number = 0;

  // 返回主页面方法
  backToHome() {
    router.pushUrl({ url: 'pages2/BasePage' });
  }

  aboutToAppear() {
    this.records = RecordManager.getRecords();
    this.totalIncome = RecordManager.getTotalIncome();
    this.totalExpense = RecordManager.getTotalExpense();
  }

  build() {
    Column({ space: 16 }) {
      Button('返回主页面')
        .fontSize(14)
        .backgroundColor('#666666')
        .fontColor(Color.White)
        .width(120)
        .height(40)
        .alignSelf(ItemAlign.Start) // 左对齐
        .margin({ bottom: 10 })
        .onClick(() => this.backToHome())

      // 收支统计区域
      Column({ space: 8 }) {
        Text('收支统计')
          .fontSize(22)
          .fontWeight(FontWeight.Bold)

        Row({ space: 40}) {
          Column() {
            Text('总收入')
              .fontSize(16)
              .fontColor('#34C759')
            Text(`¥${this.totalIncome.toFixed(2)}`)
              .fontSize(20)
              .fontWeight(FontWeight.Bold)
              .fontColor('#34C759')
          }
          .alignItems(HorizontalAlign.Center)

          Column() {
            Text('总支出')
              .fontSize(16)
              .fontColor('#FF3830')
            Text(`¥${this.totalExpense.toFixed(2)}`)
              .fontSize(20)
              .fontWeight(FontWeight.Bold)
              .fontColor('#FF3830')
          }
          .alignItems(HorizontalAlign.Center)
        }
        .justifyContent(FlexAlign.Center)
      }
      .alignItems(HorizontalAlign.Center)
      .width('100%')
      .padding({ bottom: 16 })
      .border({
        width: { bottom: 1 },
        color: '#EEEEEE'
      })

      // 历史记录列表
      Text('历史记录')
        .fontSize(18)
        .fontWeight(FontWeight.Bold)
        .width('100%')

      if (this.records.length === 0) {
        Text('暂无记录')
          .fontSize(16)
          .fontColor(Color.Gray)
          .margin({ top: 40 })
      } else {
        List({ space: 12 }) {
          ForEach(this.records, (record:Record) => {
            ListItem() {
              Column({ space: 6 }) {
                // 金额+类型
                Row() {
                  Text(record.type === '收入' ? '+' : '-')
                    .fontSize(18)
                    .fontColor(record.type === '收入' ? '#34C759' : '#FF3830')
                  Text(`¥${parseFloat(record.amount).toFixed(2)}`)
                    .fontSize(18)
                    .fontWeight(FontWeight.Bold)
                    .fontColor(record.type === '收入' ? '#34C759' : '#FF3830')
                }
                .justifyContent(FlexAlign.SpaceBetween)
                .alignItems(VerticalAlign.Center)

                // 分类+日期
                Row() {
                  Text(`分类: ${record.category}`)
                    .fontSize(14)
                    .fontColor('#666666')
                  Text(this.formatDate(record.date))
                    .fontSize(14)
                    .fontColor('#666666')
                }
                .justifyContent(FlexAlign.SpaceBetween)
              }
              .padding(12)
              .backgroundColor('#FAFAFA')
              .borderRadius(8)
            }
          })
        }
        .width('100%')
        .height('100%')
      }
    }
    .padding(20)
    .width('100%')
    .height('100%')
    .justifyContent(FlexAlign.Start)
  }

  // 格式化日期为“年-月-日”
  private formatDate(date: Date): string {
    const year = date.getFullYear();
    const month = (date.getMonth() + 1).toString().padStart(2, '0');
    const day = date.getDate().toString().padStart(2, '0');
    return `${year}-${month}-${day}`;
  }
}