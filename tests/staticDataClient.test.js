import test from 'node:test'
import assert from 'node:assert/strict'

import { resolveStaticDataPath } from '../src/utils/staticDataClient.js'

test('resolves metadata and summary snapshots', () => {
  assert.equal(resolveStaticDataPath('/meta/filters'), '/data/filters.json')
  assert.equal(resolveStaticDataPath('/meta/refresh-info'), '/data/refresh-info.json')
  assert.equal(
    resolveStaticDataPath('/summary', { month: '2025-03' }),
    '/data/summary/2025-03.json'
  )
})

test('resolves regular module snapshots', () => {
  assert.equal(
    resolveStaticDataPath('/modules/finance', { month: '2025-03' }),
    '/data/modules/finance/2025-03.json'
  )
})

test('resolves department snapshots with ASCII keys', () => {
  const context = { departmentKeys: { '内科': 'dept-001' } }

  assert.equal(
    resolveStaticDataPath('/modules/dept-performance', { month: '2025-03' }, context),
    '/data/modules/dept-performance/2025-03/all.json'
  )
  assert.equal(
    resolveStaticDataPath(
      '/modules/dept-performance',
      { month: '2025-03', department: '内科' },
      context
    ),
    '/data/modules/dept-performance/2025-03/dept-001.json'
  )
})

test('rejects an unknown department snapshot', () => {
  assert.throws(
    () =>
      resolveStaticDataPath(
        '/modules/dept-performance',
        { month: '2025-03', department: '未知科室' },
        { departmentKeys: {} }
      ),
    /未找到科室静态数据/
  )
})

test('rejects unsupported logical paths', () => {
  assert.throws(() => resolveStaticDataPath('/auth/me'), /不支持的静态数据路径/)
})
