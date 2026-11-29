import { flushPromises, shallowMount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'
import { reactive } from 'vue'
import StudentTask from './StudentTask.vue'

const enrollmentStore = vi.hoisted(() => ({
  getEnrollment: vi.fn(),
  getTask: vi.fn()
}))

vi.mock('@/stores/EnrollmentStore', () => ({
  useEnrollmentStore: () => enrollmentStore
}))
vi.mock('@/components/shell/ShellView.vue', () => ({ default: { template: '<div />' } }))
vi.mock('@/components/layouts/DefaultLayout.vue', () => ({
  default: { template: '<div><slot /></div>' }
}))
vi.mock('@/stores/CatalogStore', () => ({
  AcceptanceCriteriaType: { Disabled: 'DISABLED' },
  QuestionType: {}
}))
vi.mock('vue-router', async (importOriginal) => ({
  ...(await importOriginal<typeof import('vue-router')>()),
  useRouter: () => ({})
}))
vi.mock('vue-toastification', () => ({ useToast: () => ({ error: vi.fn() }) }))
vi.mock('vuetify/components', () => ({
  VCheckbox: { template: '<div />' },
  VForm: { template: '<form><slot /></form>' },
  VRow: { template: '<div><slot /></div>' }
}))

describe('StudentTask estimated time', () => {
  it.each([
    [20, true],
    [null, false]
  ])('renders the time estimate %s only when set', async (estimate, displayed) => {
    const task = reactive({
      title: 'Read a packet trace',
      description: 'Identify the request.',
      estimated_minutes: estimate,
      acceptance_criteria: { criteria_type: 'DISABLED' }
    })
    enrollmentStore.getTask.mockReturnValue(task)
    enrollmentStore.getEnrollment.mockResolvedValue({
      classroom: { title: 'Networking', projects: [{ title: 'Basics', tasks: [task] }] }
    })

    const wrapper = shallowMount(StudentTask, {
      props: { taskId: 1, enrollmentId: 1 },
      global: {
        renderStubDefaultSlot: true,
        stubs: ['v-container', 'v-row', 'v-col', 'v-divider']
      }
    })
    await flushPromises()

    expect(wrapper.text()).toContain(task.description)
    if (displayed) {
      expect(wrapper.text()).toContain('Estimated time: 20 min')
    } else {
      expect(wrapper.text()).not.toContain('Estimated time:')
    }
    wrapper.unmount()
  })
})
