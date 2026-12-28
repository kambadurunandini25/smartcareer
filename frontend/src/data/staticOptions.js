// Fixed UI options and marketing copy (not job-market data - that comes from the backend).
export const LEVELS = ['Beginner', 'Intermediate', 'Advanced']
export const STATUSES = ['Not Started', 'In Progress', 'Completed']

export const DEFAULT_PROFILE = {
  name: 'Student',
  college: '',
  degree: 'B.Tech',
  branch: 'Computer Science',
  graduation_year: 2027,
  target_role: 'Java Developer',
  skills: [
    { name: 'Java', level: 'Intermediate' },
    { name: 'SQL', level: 'Beginner' },
    { name: 'HTML', level: 'Intermediate' },
    { name: 'Git', level: 'Beginner' },
  ],
  interests: ['Backend'],
  projects: [],
}

export const FEATURES = [
  { icon: 'TrendingUp', title: 'Job Demand Prediction', text: 'See which roles are growing and where demand is heading over the next 3 years.', tone: 'purple' },
  { icon: 'Target', title: 'Skill Gap Analysis', text: 'Compare your skills with what employers need for your target career.', tone: 'blue' },
  { icon: 'GraduationCap', title: 'Personalized Learning', text: 'Get skill recommendations and a week-by-week roadmap built around your gaps.', tone: 'mint' },
  { icon: 'MessageCircle', title: 'Career Guidance', text: 'Ask the Career Counsellor about roles, skills, interviews and learning plans.', tone: 'lavender' },
]

export const STEPS = [
  { title: 'Explore job-market trends', text: 'Browse demand, growth and salaries for popular tech roles.' },
  { title: 'Select your target career', text: 'Pick the role you want to grow into.' },
  { title: 'Analyze your skills', text: 'Add your current skills and proficiency levels.' },
  { title: 'Discover missing skills', text: 'See exactly which skills are missing or below the required level.' },
  { title: 'Follow your personalized roadmap', text: 'Track weekly learning goals until you are career-ready.' },
]

export const SAMPLE_RESUME = `Ravi Kumar - B.Tech Computer Science
SUMMARY: Final year student with 2 years of hands-on experience building backend services.
SKILLS: Advanced Java, Spring Boot, MySQL, REST APIs, Git and GitHub. Basic knowledge of Docker. Familiar with HTML and JavaScript.
PROJECTS: Built an e-commerce backend in Java and Spring Boot with MySQL. Wrote unit tests using JUnit. Deployed the REST API on AWS EC2.
Practised data structures and algorithms on LeetCode. Strong problem solving mindset.
Used Python and pandas for a data analysis mini project and created charts with matplotlib.`

export const SAMPLE_JD = `We are hiring an engineer to join our platform team. You will be orchestrating clusters of containerized workloads at scale, automating build test and release workflows on every commit, and provisioning cloud resources declaratively from versioned configuration. Hands-on experience with Python and Linux is required. Good communication skills are important.`
