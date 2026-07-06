// ==========================================================
// pages2/HomePage.ets  首页
// ==========================================================
import router from '@ohos.router';

@Entry
@Component
struct HomePage {
  @State currentDate: string = '';

  aboutToAppear() {
    const updateDate = () => {
      const now = new Date();
      this.currentDate = `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日`;
    };
    updateDate();
    setInterval(updateDate, 60000); // 每分钟更新一次
  }

  build() {
    Stack() {
      // 背景图
      /*      Image($r('app.media.img'))
              .width('100%')
              .height('100%')
              .objectFit(ImageFit.Cover)*/

      // 内容层
      Column() {
        Text('欢迎使用记账App')
          .fontSize(32)
          .fontColor(Color.Blue)
          .fontWeight(FontWeight.Bold)
          .margin({ bottom: 12 })

        Text(this.currentDate)
          .fontSize(18)
          .fontColor(Color.Blue)
          .margin({ bottom: 40 })

        Button('开始记账', { type: ButtonType.Capsule, stateEffect: true })
          .width(200)
          .height(50)
          .onClick(() => {
            router.replaceUrl({ url: 'pages2/ExpensePage' });
          })
      }
      .justifyContent(FlexAlign.Center)
      .alignItems(HorizontalAlign.Center)
      .width('100%')
      .height('100%')
    }
    .width('100%')
    .height('100%')
  }
}