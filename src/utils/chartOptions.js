const axisLabel = {
  color: '#7b8ca5',
  fontSize: 12
}

const axisLine = {
  lineStyle: {
    color: '#dfe7f3'
  }
}

export function createCategoryAxis(data) {
  return {
    type: 'category',
    data,
    axisTick: { show: false },
    axisLabel,
    axisLine
  }
}

export function createValueAxis(formatter) {
  return {
    type: 'value',
    axisLabel: formatter ? { ...axisLabel, formatter } : axisLabel,
    splitLine: {
      lineStyle: {
        color: '#eef2f7'
      }
    }
  }
}

export function createLegend() {
  return {
    top: 4,
    textStyle: {
      color: '#6f8096'
    }
  }
}

export function createLineSeries(name, data, extra = {}) {
  return {
    name,
    type: 'line',
    smooth: true,
    symbol: 'circle',
    symbolSize: 8,
    lineStyle: {
      width: 3
    },
    emphasis: {
      focus: 'series'
    },
    data,
    ...extra
  }
}

export function createBarSeries(name, data, extra = {}) {
  return {
    name,
    type: 'bar',
    barMaxWidth: 22,
    emphasis: {
      focus: 'series'
    },
    data,
    ...extra
  }
}

export function createPieOption(data, radius = ['46%', '68%']) {
  return {
    tooltip: { trigger: 'item' },
    legend: {
      bottom: 0,
      textStyle: {
        color: '#6f8096'
      }
    },
    series: [
      {
        type: 'pie',
        radius,
        center: ['50%', '46%'],
        label: {
          color: '#5f6f85'
        },
        data
      }
    ]
  }
}
