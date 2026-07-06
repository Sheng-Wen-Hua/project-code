// IncomePage.ets
import router from '@ohos.router';
import { BasePage } from './BasePage';
interface Item {
  pic: Resource;
  name: string;
}
@Entry
@Component
struct IncomePage {
  private items: Item[] = [
    { pic: $r('app.media.gz'),  name: '工资' },
    { pic: $r('app.media.jz'),  name: '兼职' },
    { pic: $r('app.media.lc'),  name: '理财' },
    { pic: $r('app.media.hb'),  name: '红包' },
    { pic: $r('app.media.zz'),  name: '转账' },
    { pic: $r('app.media.bx'),  name: '报销' },
    { pic: $r('app.media.qt'),  name: '其他' }

  ];
  build() {
    Stack() {
      Column() {
        BasePage()
        Grid() {
          ForEach(this.items, (item: Item) => {
            GridItem() {
              Column() {
                Image(item.pic)
                  .width(48).height(48)
                  .margin({ bottom: 4 })
                Text(item.name).fontSize(12)
              }
              .onClick(() => {
                // 点击 → 带参数跳转计算器
                router.pushUrl({
                  url: 'pages2/IncomePage',
                  params: {
                    type: 'income',
                    category: item.name,
                    icon: item.name          // 也可传文件名，这里用分类名当图标
                  }
                });
              })
            }
          })
        }
        .columnsTemplate('1fr 1fr 1fr')
        .rowsGap(16).columnsGap(16)
        .padding(16)
      }
    }
    .width('100%').height('100%')
  }
}
