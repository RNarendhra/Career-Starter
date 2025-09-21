// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// Global state
let currentUser = null;
let authToken = null;

// DOM Elements
const authPage = document.getElementById('authPage');
const dashboardPage = document.getElementById('dashboardPage');
const careersPage = document.getElementById('careersPage');
const jobsPage = document.getElementById('jobsPage');
const logoutBtn = document.getElementById('logoutBtn');
const loadingSpinner = document.getElementById('loadingSpinner');

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    checkAuthStatus();
    setupEventListeners();
    loadUserStats();
});

// Check if user is authenticated
function checkAuthStatus() {
    const token = localStorage.getItem('authToken');
    if (token) {
        authToken = token;
        showAuthenticatedUI();
        loadDashboard();
    } else {
        showAuthUI();
    }
}

// Show authentication UI
function showAuthUI() {
    authPage.classList.add('active');
    dashboardPage.classList.remove('active');
    careersPage.classList.remove('active');
    jobsPage.classList.remove('active');
    logoutBtn.style.display = 'none';
}

// Show authenticated UI
function showAuthenticatedUI() {
    authPage.classList.remove('active');
    dashboardPage.classList.add('active');
    logoutBtn.style.display = 'block';
}

// Setup event listeners
function setupEventListeners() {
    // Auth forms
    document.getElementById('loginForm').addEventListener('submit', handleLogin);
    document.getElementById('registerForm').addEventListener('submit', handleRegister);
    
    // Profile form
    document.getElementById('profileForm').addEventListener('submit', handleProfileSave);
}

// Switch between login and register tabs
function switchTab(tab) {
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');
    const tabBtns = document.querySelectorAll('.tab-btn');
    
    tabBtns.forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
    
    if (tab === 'login') {
        loginForm.classList.add('active');
        registerForm.classList.remove('active');
    } else {
        registerForm.classList.add('active');
        loginForm.classList.remove('active');
    }
}

// Handle login
async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email, password }),
        });
        
        if (response.ok) {
            const data = await response.json();
            authToken = data.access_token;
            localStorage.setItem('authToken', authToken);
            showAuthenticatedUI();
            loadDashboard();
            showToast('Login successful!', 'success');
        } else {
            const error = await response.json();
            showToast(error.detail || 'Login failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

// Handle register
async function handleRegister(e) {
    e.preventDefault();
    
    const email = document.getElementById('registerEmail').value;
    const password = document.getElementById('registerPassword').value;
    
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email, password }),
        });
        
        if (response.ok) {
            const data = await response.json();
            authToken = data.access_token;
            localStorage.setItem('authToken', authToken);
            showAuthenticatedUI();
            loadDashboard();
            showToast('Registration successful!', 'success');
        } else {
            const error = await response.json();
            showToast(error.detail || 'Registration failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

// Handle logout
function logout() {
    authToken = null;
    localStorage.removeItem('authToken');
    showAuthUI();
    showToast('Logged out successfully', 'success');
}

// Handle profile save
async function handleProfileSave(e) {
    e.preventDefault();
    
    const name = document.getElementById('profileName').value;
    const skills = document.getElementById('skills').value.split(',').map(s => s.trim()).filter(s => s);
    const experienceLevel = document.getElementById('experienceLevel').value;
    const interests = document.getElementById('interests').value.split(',').map(s => s.trim()).filter(s => s);
    
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE_URL}/profile`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`,
            },
            body: JSON.stringify({
                name,
                skills,
                experience_level: experienceLevel,
                interests,
            }),
        });
        
        if (response.ok) {
            showToast('Profile saved successfully!', 'success');
            
            // Update profile display
            const profile = { name, skills, experience_level: experienceLevel, interests };
            updateProfileDisplay(profile);
            
            // Switch to display mode
            document.getElementById('profileDisplay').style.display = 'block';
            document.getElementById('profileForm').style.display = 'none';
            
            // Reload recommendations with new profile data
            loadRecommendations();
        } else {
            const error = await response.json();
            showToast(error.detail || 'Failed to save profile', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

// Load dashboard
async function loadDashboard() {
    await Promise.all([
        loadProfile(),
        loadRecommendations()
    ]);
}

// Load profile
async function loadProfile() {
    try {
        const response = await fetch(`${API_BASE_URL}/profile`, {
            headers: {
                'Authorization': `Bearer ${authToken}`,
            },
        });
        
        if (response.ok) {
            const profile = await response.json();
            
            // Populate form fields
            document.getElementById('profileName').value = profile.name || '';
            document.getElementById('skills').value = profile.skills ? profile.skills.join(', ') : '';
            document.getElementById('experienceLevel').value = profile.experience_level || '';
            document.getElementById('interests').value = profile.interests ? profile.interests.join(', ') : '';
            
            // Update profile display
            updateProfileDisplay(profile);
            
            // Show profile display and hide form
            document.getElementById('profileDisplay').style.display = 'block';
            document.getElementById('profileForm').style.display = 'none';
        } else {
            // No profile exists yet, show form
            document.getElementById('profileDisplay').style.display = 'none';
            document.getElementById('profileForm').style.display = 'block';
        }
    } catch (error) {
        console.error('Error loading profile:', error);
        // Show form if there's an error
        document.getElementById('profileDisplay').style.display = 'none';
        document.getElementById('profileForm').style.display = 'block';
    }
}

// Update profile display
function updateProfileDisplay(profile) {
    document.getElementById('displayName').textContent = profile.name || 'Not specified';
    document.getElementById('displayExperience').textContent = profile.experience_level || 'Not specified';
    document.getElementById('displayInterests').textContent = profile.interests ? profile.interests.join(', ') : 'Not specified';
    
    // Update skills display
    const skillsContainer = document.getElementById('displaySkills');
    skillsContainer.innerHTML = '';
    
    if (profile.skills && profile.skills.length > 0) {
        profile.skills.forEach(skill => {
            const skillElement = document.createElement('span');
            skillElement.className = 'profile-skill';
            skillElement.textContent = skill;
            skillsContainer.appendChild(skillElement);
        });
    } else {
        skillsContainer.innerHTML = '<span style="color: #666; font-style: italic;">No skills added yet</span>';
    }
}

// Toggle profile edit mode
function toggleProfileEdit() {
    const profileDisplay = document.getElementById('profileDisplay');
    const profileForm = document.getElementById('profileForm');
    
    if (profileDisplay.style.display === 'none') {
        profileDisplay.style.display = 'block';
        profileForm.style.display = 'none';
    } else {
        profileDisplay.style.display = 'none';
        profileForm.style.display = 'block';
    }
}

// Load recommendations
async function loadRecommendations() {
    try {
        const response = await fetch(`${API_BASE_URL}/careers/recommend`, {
            headers: {
                'Authorization': `Bearer ${authToken}`,
            },
        });
        
        if (response.ok) {
            const recommendations = await response.json();
            displayRecommendations(recommendations);
        }
    } catch (error) {
        console.error('Error loading recommendations:', error);
    }
}

// Display recommendations
function displayRecommendations(recommendations) {
    const container = document.getElementById('recommendationsContainer');
    
    if (recommendations.length === 0) {
        container.innerHTML = '<p>Complete your profile to get personalized recommendations!</p>';
        return;
    }
    
    container.innerHTML = recommendations.map(rec => `
        <div class="recommendation-card">
            <div class="recommendation-header">
                <h4 class="recommendation-title">${rec.career.title}</h4>
                <span class="match-percentage">${rec.match_percentage}% Match</span>
            </div>
            <div class="progress-bar">
                <div class="progress-fill" style="width: ${rec.match_percentage}%"></div>
            </div>
            <p>${rec.career.description}</p>
            ${rec.missing_skills.length > 0 ? `
                <div class="missing-skills">
                    <strong>Missing Skills:</strong>
                    ${rec.missing_skills.map(skill => `<span class="skill-badge">${skill}</span>`).join('')}
                </div>
            ` : ''}
            <div class="recommendation-actions">
                <button class="btn-primary" onclick="getSkillSuggestions(${rec.career.id}, '${rec.career.title}')">
                    Get Skill Suggestions
                </button>
                <button class="btn-secondary" onclick="trackCareerView()">
                    View Details
                </button>
            </div>
        </div>
    `).join('');
    
    // Update progress summary
    const profile = {
        skills: document.getElementById('skills').value.split(',').map(s => s.trim()).filter(s => s)
    };
    updateProgressSummary(profile, recommendations);
}

// Show page
function showPage(pageName) {
    // Hide all pages
    document.querySelectorAll('.page').forEach(page => page.classList.remove('active'));
    
    // Show selected page
    document.getElementById(`${pageName}Page`).classList.add('active');
    
    // Load page data
    switch (pageName) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'careers':
            loadCareers();
            break;
        case 'jobs':
            loadJobs();
            break;
    }
}

// Load careers
async function loadCareers() {
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE_URL}/careers`);
        
        if (response.ok) {
            const careers = await response.json();
            displayCareers(careers);
            populateFilters(careers);
        }
    } catch (error) {
        showToast('Error loading careers', 'error');
    } finally {
        showLoading(false);
    }
}

// Display careers
function displayCareers(careers) {
    const container = document.getElementById('careersGrid');
    
    container.innerHTML = careers.map(career => `
        <div class="career-card">
            <h3 class="career-title">${career.title}</h3>
            <p class="career-description">${career.description}</p>
            
            <div class="career-skills">
                <h4>Required Skills:</h4>
                <div class="skills-list">
                    ${career.required_skills.map(skill => `<span class="skill-tag">${skill}</span>`).join('')}
                </div>
            </div>
            
            <div class="career-steps">
                <h4>Steps to Get Started:</h4>
                <ul class="steps-list">
                    ${career.steps.map(step => `<li>${step}</li>`).join('')}
                </ul>
            </div>
            
            <a href="${career.apply_link}" target="_blank" class="apply-btn">Learn More</a>
        </div>
    `).join('');
}

// Populate filters
function populateFilters(careers) {
    const roleFilter = document.getElementById('roleFilter');
    const skillFilter = document.getElementById('skillFilter');
    
    // Get unique roles
    const roles = [...new Set(careers.map(c => c.title))];
    roleFilter.innerHTML = '<option value="">All Roles</option>' +
        roles.map(role => `<option value="${role}">${role}</option>`).join('');
    
    // Get unique skills
    const allSkills = careers.flatMap(c => c.required_skills);
    const uniqueSkills = [...new Set(allSkills)];
    skillFilter.innerHTML = '<option value="">All Skills</option>' +
        uniqueSkills.map(skill => `<option value="${skill}">${skill}</option>`).join('');
}

// Filter careers
function filterCareers() {
    const roleFilter = document.getElementById('roleFilter').value;
    const skillFilter = document.getElementById('skillFilter').value;
    
    const cards = document.querySelectorAll('.career-card');
    
    cards.forEach(card => {
        const title = card.querySelector('.career-title').textContent;
        const skills = card.querySelectorAll('.skill-tag');
        const skillTexts = Array.from(skills).map(skill => skill.textContent);
        
        const roleMatch = !roleFilter || title === roleFilter;
        const skillMatch = !skillFilter || skillTexts.includes(skillFilter);
        
        if (roleMatch && skillMatch) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
}

// Load jobs
async function loadJobs() {
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE_URL}/jobs`);
        
        if (response.ok) {
            const jobs = await response.json();
            displayJobs(jobs);
        }
    } catch (error) {
        showToast('Error loading jobs', 'error');
    } finally {
        showLoading(false);
    }
}

// Display jobs
function displayJobs(jobs) {
    const container = document.getElementById('jobsGrid');
    
    container.innerHTML = jobs.map(job => `
        <div class="job-card">
            <div class="job-header">
                <div>
                    <h3 class="job-title">${job.title}</h3>
                    <p class="job-company">${job.company}</p>
                    <p class="job-location">${job.location}</p>
                </div>
                <div class="job-salary">${job.salary}</div>
            </div>
            <p class="job-description">${job.description}</p>
            <a href="${job.apply_link}" target="_blank" class="apply-btn">Apply Now</a>
        </div>
    `).join('');
}

// Show loading spinner
function showLoading(show) {
    loadingSpinner.style.display = show ? 'block' : 'none';
}

// Show toast notification
function showToast(message, type = 'success') {
    const toastContainer = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    toastContainer.appendChild(toast);
    
    // Remove toast after 3 seconds
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

// Progress tracking functionality
let userStats = {
    careersViewed: 0,
    totalSkills: 0,
    avgMatch: 0
};

// Load user stats from localStorage
function loadUserStats() {
    const savedStats = localStorage.getItem('userStats');
    if (savedStats) {
        userStats = JSON.parse(savedStats);
    }
}

// Save user stats to localStorage
function saveUserStats() {
    localStorage.setItem('userStats', JSON.stringify(userStats));
}

// Update progress summary
function updateProgressSummary(profile, recommendations) {
    const progressSummary = document.getElementById('progressSummary');
    
    if (profile && profile.skills) {
        userStats.totalSkills = profile.skills.length;
        
        if (recommendations && recommendations.length > 0) {
            const totalMatch = recommendations.reduce((sum, rec) => sum + rec.match_percentage, 0);
            userStats.avgMatch = Math.round(totalMatch / recommendations.length);
        }
        
        // Update display
        document.getElementById('totalSkills').textContent = userStats.totalSkills;
        document.getElementById('avgMatch').textContent = userStats.avgMatch + '%';
        document.getElementById('careersViewed').textContent = userStats.careersViewed;
        
        // Show progress summary
        progressSummary.style.display = 'block';
        
        // Save stats
        saveUserStats();
    }
}

// Track career view
function trackCareerView() {
    userStats.careersViewed++;
    saveUserStats();
}

// Get skill suggestions for a specific career
async function getSkillSuggestions(careerId, careerTitle) {
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE_URL}/careers/${careerId}/skill-suggestions`, {
            headers: {
                'Authorization': `Bearer ${authToken}`,
            },
        });
        
        if (response.ok) {
            const suggestions = await response.json();
            displaySkillSuggestions(suggestions);
        } else {
            showToast('Failed to load skill suggestions', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

// Display skill suggestions in a modal
function displaySkillSuggestions(suggestions) {
    // Create modal HTML
    const modalHTML = `
        <div id="skillSuggestionsModal" class="modal-overlay">
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Skill Development Plan for ${suggestions.career_title}</h2>
                    <button class="modal-close" onclick="closeSkillSuggestionsModal()">&times;</button>
                </div>
                <div class="modal-body">
                    ${suggestions.missing_skills.length > 0 ? `
                        <div class="missing-skills-section">
                            <h3>🎯 Skills You Need to Develop</h3>
                            <div class="skills-grid">
                                ${suggestions.missing_skills.map(skill => `<span class="skill-tag missing">${skill}</span>`).join('')}
                            </div>
                        </div>
                    ` : `
                        <div class="congratulations-section">
                            <h3>🎉 Congratulations!</h3>
                            <p>You already have all the required skills for ${suggestions.career_title}!</p>
                        </div>
                    `}
                    
                    <div class="suggestions-section">
                        <h3>💡 How to Develop These Skills</h3>
                        <ul class="suggestions-list">
                            ${suggestions.skill_suggestions.map(suggestion => `<li>${suggestion}</li>`).join('')}
                        </ul>
                    </div>
                    
                    <div class="resources-section">
                        <h3>📚 Learning Resources</h3>
                        <ul class="resources-list">
                            ${suggestions.learning_resources.map(resource => `<li>${resource}</li>`).join('')}
                        </ul>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn-primary" onclick="addMissingSkillsToProfile('${suggestions.missing_skills.join(',')}')">
                        Add Missing Skills to My Profile
                    </button>
                    <button class="btn-secondary" onclick="closeSkillSuggestionsModal()">
                        Close
                    </button>
                </div>
            </div>
        </div>
    `;
    
    // Add modal to page
    document.body.insertAdjacentHTML('beforeend', modalHTML);
}

// Close skill suggestions modal
function closeSkillSuggestionsModal() {
    const modal = document.getElementById('skillSuggestionsModal');
    if (modal) {
        modal.remove();
    }
}

// Add missing skills to user profile
async function addMissingSkillsToProfile(missingSkillsString) {
    if (!missingSkillsString || missingSkillsString.trim() === '') {
        showToast('No missing skills to add', 'info');
        return;
    }
    
    const missingSkills = missingSkillsString.split(',').map(s => s.trim()).filter(s => s);
    
    // Get current skills
    const skillsValue = document.getElementById('skills').value || '';
    const currentSkills = skillsValue.split(',').map(s => s.trim()).filter(s => s);
    
    // Combine with missing skills (avoid duplicates)
    const allSkills = [...new Set([...currentSkills, ...missingSkills])];
    
    // Update the skills field
    document.getElementById('skills').value = allSkills.join(', ');
    
    // Save the updated profile
    try {
        showLoading(true);
        const response = await fetch(`${API_BASE_URL}/profile`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`,
            },
            body: JSON.stringify({
                name: document.getElementById('profileName').value,
                skills: allSkills,
                experience_level: document.getElementById('experienceLevel').value,
                interests: document.getElementById('interests').value.split(',').map(s => s.trim()).filter(s => s),
            }),
        });
        
        if (response.ok) {
            showToast('Missing skills added to your profile!', 'success');
            closeSkillSuggestionsModal();
            
            // Update profile display with new skills
            const updatedProfile = {
                name: document.getElementById('profileName').value,
                skills: allSkills,
                experience_level: document.getElementById('experienceLevel').value,
                interests: document.getElementById('interests').value.split(',').map(s => s.trim()).filter(s => s)
            };
            updateProfileDisplay(updatedProfile);
            
            // Reload recommendations with updated profile
            loadRecommendations();
        } else {
            showToast('Failed to update profile', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}
