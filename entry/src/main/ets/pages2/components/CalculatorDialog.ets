// entry/src/main/ets/components/CalculatorDialog.ets
import { CalcResult } from '../model/CalculatorModel';
import router from '@ohos.router';
@Component
export struct CalculatorDialog {
  @Link isVisible: boolean;
  @Link amount: string;
  @State currentInput: string = '0';
  @State currentExpression: string = '';
  @State currentOperator: string = '';
  @State previousValue: number = 0;
  @State resetOnNextInput: boolean = false;

  category: string = '';
  type: string = '';
  onCalculateResult: (result: CalcResult) => void = () => {};
  exitToHome() {
    this.isVisible = false; // 关闭弹窗
    router.pushUrl({ url: 'pages/Index' }); // 跳转到主页面（根据你的主页面路径调整）
  }
  // 颜色映射函数
  getButtonColor(type: string): Color | number {
    switch (type) {
      case 'light': return Color.White;
      case 'gray': return Color.Gray;
      case 'orange': return 0xFF9500;
      case 'green': return 0x34C759;
      case 'red': return 0xFF3830;
      default: return Color.White;
    }
  }

  getTextColor(type: string): Color {
    return type === 'light' ? Color.Black : Color.White;
  }

  build() {
    Column() {
      // 显示区域
      Column() {
        Text(this.currentExpression)
          .fontSize(16)
          .fontColor(Color.Gray)
          .textAlign(TextAlign.End)
          .width('100%')
          .padding({ right: 8 })

        Text(this.currentInput)
          .fontSize(32)
          .fontColor(Color.Black)
          .textAlign(TextAlign.End)
          .width('100%')
          .padding({ right: 8 })
      }
      .width('100%')
      .height(120)
      .padding(16)
      .backgroundColor(Color.White)

      // 按钮网格区域 - 直接在Grid中创建每个按钮
      Grid() {
        // 第一行
        GridItem() {
          Button('C')
            .onClick(() => this.handleClear())
            .backgroundColor(this.getButtonColor('gray'))
            .fontColor(this.getTextColor('gray'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('←')
            .onClick(() => this.handleBackspace())
            .backgroundColor(this.getButtonColor('gray'))
            .fontColor(this.getTextColor('gray'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('%')
            .onClick(() => this.handlePercentage())
            .backgroundColor(this.getButtonColor('gray'))
            .fontColor(this.getTextColor('gray'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('÷')
            .onClick(() => this.handleOperator('÷'))
            .backgroundColor(this.getButtonColor('orange'))
            .fontColor(this.getTextColor('orange'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }

        // 第二行
        GridItem() {
          Button('7')
            .onClick(() => this.handleNumber('7'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('8')
            .onClick(() => this.handleNumber('8'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('9')
            .onClick(() => this.handleNumber('9'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('×')
            .onClick(() => this.handleOperator('×'))
            .backgroundColor(this.getButtonColor('orange'))
            .fontColor(this.getTextColor('orange'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }

        // 第三行
        GridItem() {
          Button('4')
            .onClick(() => this.handleNumber('4'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('5')
            .onClick(() => this.handleNumber('5'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('6')
            .onClick(() => this.handleNumber('6'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('-')
            .onClick(() => this.handleOperator('-'))
            .backgroundColor(this.getButtonColor('orange'))
            .fontColor(this.getTextColor('orange'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }

        // 第四行
        GridItem() {
          Button('1')
            .onClick(() => this.handleNumber('1'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('2')
            .onClick(() => this.handleNumber('2'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('3')
            .onClick(() => this.handleNumber('3'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('+')
            .onClick(() => this.handleOperator('+'))
            .backgroundColor(this.getButtonColor('orange'))
            .fontColor(this.getTextColor('orange'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }

        // 第五行
        GridItem() {
          Button('0')
            .onClick(() => this.handleNumber('0'))
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('.')
            .onClick(() => this.handleDecimalPoint())
            .backgroundColor(this.getButtonColor('light'))
            .fontColor(this.getTextColor('light'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('✗')
            .onClick(() => this.handleCancel())
            .backgroundColor(this.getButtonColor('red'))
            .fontColor(this.getTextColor('red'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }
        GridItem() {
          Button('✓')
            .onClick(() => this.handleConfirm())
            .backgroundColor(this.getButtonColor('green'))
            .fontColor(this.getTextColor('green'))
            .fontSize(20)
            .borderRadius(0)
            .width('80%')
            .height('80%')
        }

        // 第六行
        GridItem() {
          Button('=')
            .onClick(() => this.handleEquals())
            .backgroundColor(this.getButtonColor('orange'))
            .fontColor(this.getTextColor('orange'))
            .fontSize(20)
            .borderRadius(0)
            .width('100%')
            .height('100%')
        }
      }
      .columnsTemplate('1fr 1fr 1fr 1fr')
      .rowsTemplate('1fr 1fr 1fr 1fr 1fr 1fr')
      .width('100%')
      .height('75%')
    }
    .width('100%')
    .height('100%')
    .backgroundColor(Color.White)
    .borderRadius({ topLeft: 16, topRight: 16 })
  }

  // 其他方法保持不变...
  private handleNumber(num: string): void {
    if (this.resetOnNextInput) {
      this.currentInput = '0';
      this.resetOnNextInput = false;
    }

    if (this.currentInput === '0') {
      this.currentInput = num;
    } else {
      if (this.isWithinInputLimit()) {
        this.currentInput += num;
      }
    }
  }

  private handleOperator(operator: string): void {
    if (this.currentOperator !== '') {
      this.calculate();
    }

    this.previousValue = parseFloat(this.currentInput);
    this.currentOperator = operator;
    this.currentExpression = this.formatNumber(this.previousValue) + ' ' + operator;
    this.resetOnNextInput = true;
  }

  private handleEquals(): void {
    if (this.currentOperator === '') {
      return;
    }
    this.calculate();
  }

  private handleDecimalPoint(): void {
    if (!this.currentInput.includes('.')) {
      this.currentInput += '.';
    }
  }

  private handleClear(): void {
    this.currentInput = '0';
    this.currentExpression = '';
    this.currentOperator = '';
    this.previousValue = 0;
    this.resetOnNextInput = false;
  }

  private handleBackspace(): void {
    if (this.currentInput.length > 1) {
      this.currentInput = this.currentInput.slice(0, -1);
    } else {
      this.currentInput = '0';
    }
  }

  private handlePercentage(): void {
    const currentValue = parseFloat(this.currentInput);
    const percentageValue = currentValue / 100;
    this.currentInput = percentageValue.toString();
  }

  private handleCancel(): void {
    this.isVisible = false;
  }

  private handleConfirm(): void {
    const result: CalcResult = {
      amount: this.currentInput,
      category: this.category,
      type: this.type
    };

    this.amount = this.currentInput;

    if (this.onCalculateResult) {
      this.onCalculateResult(result);
    }

    this.isVisible = false;
  }

  private calculate(): void {
    const currentValue = parseFloat(this.currentInput);
    let result: number;

    try {
      switch (this.currentOperator) {
        case '+':
          result = this.previousValue + currentValue;
          break;
        case '-':
          result = this.previousValue - currentValue;
          break;
        case '×':
          result = this.previousValue * currentValue;
          break;
        case '÷':
          if (currentValue === 0) {
            this.showError('不能除以零');
            return;
          }
          result = this.previousValue / currentValue;
          break;
        default:
          return;
      }

      result = this.enforceNumberLimit(result);
      this.currentInput = this.removeTrailingZeros(result.toString());
      this.currentExpression = this.formatNumber(this.previousValue) + ' ' +
      this.currentOperator + ' ' +
      this.formatNumber(currentValue) + ' =';
      this.currentOperator = '';
      this.resetOnNextInput = true;

    } catch (error) {
      this.showError('计算错误');
    }
  }

  private isWithinInputLimit(): boolean {
    const parts = this.currentInput.split('.');
    if (parts.length === 1) {
      return parts[0].length < 9;
    } else if (parts.length === 2) {
      return parts[0].length < 9 && parts[1].length < 2;
    }
    return true;
  }

  private enforceNumberLimit(value: number): number {
    let str = value.toString();
    let parts = str.split('.');

    if (parts[0].length > 9) {
      parts[0] = parts[0].substring(0, 9);
    }

    if (parts.length > 1 && parts[1].length > 2) {
      parts[1] = parts[1].substring(0, 2);
    }

    return parseFloat(parts.join('.'));
  }

  private formatNumber(value: number): string {
    return this.removeTrailingZeros(value.toString());
  }

  private removeTrailingZeros(numStr: string): string {
    if (numStr.includes('.')) {
      numStr = numStr.replace(/\.?0+$/, '');
    }
    return numStr === '' ? '0' : numStr;
  }

  private showError(message: string): void {
    console.error('Calculator Error:', message);
    this.currentInput = '0';
    this.currentExpression = message;
    this.resetOnNextInput = true;
  }
}
