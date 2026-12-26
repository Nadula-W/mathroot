"""Authenticated assessment workflow, using disposable in-memory records."""
from dataclasses import asdict
from app.topics.development.binomial.manual import BinomialTopic
from app.main import app
from app.supabase_auth import current_user

def seed(client, count=3, test_id='test-one'):
    questions = [asdict(BinomialTopic().generate_question('easy')) for _ in range(count)]
    client.db.setdefault('mathroot_tests', []).append({'id': test_id, 'title': 'Binomial test', 'class_id': 'demo3', 'teacher_id': 'teacher', 'questions': questions})
    return questions

def enroll(client):
    return client.post('/api/classes/join', json={'class_id': 'demo3', 'join_code': 'secret-code'})

def teacher(client, id='teacher'):
    client.user.update(id=id, role='teacher', requested_role='teacher')

def test_join_discovery_and_direct_link_authorization(client):
    seed(client)
    assert client.get('/api/student/classes').json() == []
    assert client.get('/api/tests?class_id=demo3').status_code == 403
    assert client.get('/api/tests/test-one').status_code == 403
    assert client.get('/api/tests/test-one/progress').status_code == 403
    assert client.post('/api/classes/join', json={'class_id': 'demo3', 'join_code': 'wrong-code'}).status_code == 403
    assert client.post('/api/classes/join', json={'class_id': 'missing', 'join_code': 'secret-code'}).status_code == 404
    assert enroll(client).json()['status'] == 'joined'
    assert enroll(client).json()['status'] == 'already_enrolled'
    assert len(client.db['mathroot_class_members']) == 1
    assert client.get('/api/student/classes').json()[0]['class_id'] == 'demo3'
    assert len(client.get('/api/tests?class_id=demo3').json()) == 1
    public = client.get('/api/tests/test-one').json()
    assert 'correct_option_id' not in str(public)
    assert 'misconception' not in str(public)
    assert client.get('/api/tests/test-one/progress').json()['answers'] == []

def test_resume_scoring_duplicate_and_results(client):
    questions = seed(client); enroll(client)
    for index, question in enumerate(questions):
        option = question['correct_option_id'] if index != 1 else next(o['id'] for o in question['options'] if o['id'] != question['correct_option_id'])
        payload = {'question_id': question['id'], 'option_id': option, 'student_id': 'forged-user'}
        response = client.post('/api/tests/test-one/answers/submit', json=payload)
        assert response.status_code == 200
        assert 'correct_answer' in response.json()
        # A retry with a different selection must return the original persisted answer.
        payload['option_id'] = next(o['id'] for o in question['options'] if o['id'] != option)
        duplicate = client.post('/api/tests/test-one/answers/submit', json=payload)
        assert duplicate.status_code == 200
        assert duplicate.json()['selected_option'] == response.json()['selected_option']
        saved = client.get('/api/tests/test-one/progress').json()
        assert len(saved['answers']) == index + 1
        assert saved['status'] == ('Completed' if index == 2 else 'In Progress')
        assert len(saved['answers']) == len(client.db['mathroot_answers'])
    assert {r['student_id'] for r in client.db['mathroot_answers']} == {'student'}
    assert saved['correct'] == 2 and saved['incorrect'] == 1 and saved['percentage'] == 66.7
    assert len(client.get('/api/student/results').json()) == 1
    teacher(client)
    summary = client.get('/api/tests/test-one/results').json()
    assert summary['completed_count'] == 1 and summary['enrolled_count'] == 1
    assert summary['average_score'] == 66.7
    assert summary['students'][0]['full_name'] == 'Student Name'
    assert summary['topics_results'][0]['misconceptions']
    assert len(client.get('/api/tests/test-one/students/student').json()['answers']) == 3

def test_roles_ownership_and_deletion(client):
    q = seed(client, 1)[0]; seed(client, 1, 'keep-me'); enroll(client)
    client.post('/api/tests/test-one/answers/submit', json={'question_id': q['id'], 'option_id': q['correct_option_id']})
    for path in ['/api/teacher/tests', '/api/tests/test-one/results', '/api/tests/test-one/students/student']:
        assert client.get(path).status_code == 403
    assert client.delete('/api/tests/test-one').status_code == 403
    teacher(client, 'other-teacher')
    assert client.get('/api/tests/test-one/results').status_code == 403
    assert client.get('/api/tests/test-one/students/student').status_code == 403
    assert client.delete('/api/tests/test-one').status_code == 403
    teacher(client)
    assert len(client.get('/api/teacher/tests').json()) == 2
    assert client.delete('/api/tests/test-one').status_code == 200
    assert [r['id'] for r in client.db['mathroot_tests']] == ['keep-me']
    assert client.db['mathroot_answers'] == []
    assert len(client.db['mathroot_classes']) == 1
    assert len(client.db['mathroot_class_members']) == 1
    assert client.get('/api/tests/test-one').status_code == 404

def test_pending_teacher_and_missing_token(client):
    seed(client)
    client.user['requested_role'] = 'teacher'
    assert enroll(client).status_code == 403
    assert client.get('/api/teacher/tests').status_code == 403
    app.dependency_overrides.pop(current_user)
    assert client.get('/api/student/classes').status_code == 401
    assert client.get('/api/tests/test-one').status_code == 401
    assert client.delete('/api/tests/test-one').status_code == 401

def test_invalid_question_and_option(client):
    question = seed(client, 1)[0]; enroll(client)
    assert client.post('/api/tests/test-one/answers/submit', json={'question_id': 'missing', 'option_id': 'missing'}).status_code == 404
    assert client.post('/api/tests/test-one/answers/submit', json={'question_id': question['id'], 'option_id': 'missing'}).status_code == 422
    assert not client.db.get('mathroot_answers')

def test_create_test_persists_and_uses_configured_generator(client, monkeypatch):
    from app import assessments
    generator = BinomialTopic()
    calls = []
    class Generator:
        def generate_question(self, difficulty):
            calls.append(difficulty)
            return generator.generate_question(difficulty)
    monkeypatch.setitem(assessments.TOPICS, 'binomial', Generator())
    teacher(client)
    response = client.post('/api/tests', json={'title': 'Three questions', 'class_id': 'demo3', 'topic_ids': ['binomial'], 'questions_per_topic': 3, 'difficulty': 'medium'})
    assert response.status_code == 200
    assert calls == ['medium'] * 3
    assert response.json()['question_count'] == 3
    assert len(client.db['mathroot_tests'][0]['questions']) == 3
    assert 'correct_option_id' not in str(response.json())
    client.user.update(id='student', role='student', requested_role='student')
    enroll(client)
    assert client.get('/api/tests?class_id=demo3').json()[0]['test_id'] == response.json()['test_id']


def test_indices_logs_preview_combines_custom_and_generated_questions(client, monkeypatch):
    teacher(client)
    monkeypatch.setenv('MATHROOT_INDICES_LOGS_MODE', 'manual')
    payload = {
        'title': 'Indices practice',
        'class_id': 'demo3',
        'topic_ids': ['indices_logs'],
        'questions_per_topic': 1,
        'difficulty': 'easy',
        'custom_questions': [{
            'statement': 'What is 2 to the power 3?',
            'options': ['6', '8', '9', '12'],
            'correct_option_index': 1,
            'explanation': '2 × 2 × 2 = 8.',
        }],
    }

    preview = client.post('/api/tests/preview', json=payload)
    assert preview.status_code == 200
    preview_questions = preview.json()['questions']
    assert len(preview_questions) == 2
    custom = next(q for q in preview_questions if q['source_expression'] == 'teacher-authored')
    assert custom['statement'] == payload['custom_questions'][0]['statement']
    assert next(o for o in custom['options'] if o['id'] == custom['correct_option_id'])['text'] == '8'
    assert custom['explanation'] == payload['custom_questions'][0]['explanation']

    created = client.post('/api/tests', json={
        **payload,
        'prepared_questions': preview_questions,
    })
    assert created.status_code == 200
    assert created.json()['question_count'] == 2
    saved = client.db['mathroot_tests'][0]['questions']
    assert [question['id'] for question in saved] == [question['id'] for question in preview_questions]
    assert [question['statement'] for question in saved] == [question['statement'] for question in preview_questions]
    assert 'correct_option_id' not in str(created.json())
    assert 'explanation' not in str(created.json())

    client.user.update(id='student', role='student', requested_role='student')
    enroll(client)
    public_test = client.get(f"/api/tests/{created.json()['test_id']}").json()
    assert 'correct_option_id' not in str(public_test)
    assert 'explanation' not in str(public_test)
    custom_public = next(
        question for question in public_test['questions']
        if question['statement'] == payload['custom_questions'][0]['statement']
    )
    custom_question = next(
        question for question in saved
        if question['statement'] == payload['custom_questions'][0]['statement']
    )
    submitted = client.post(
        f"/api/tests/{created.json()['test_id']}/answers/submit",
        json={
            'question_id': custom_public['question_id'],
            'option_id': custom_question['correct_option_id'],
        },
    )
    assert submitted.status_code == 200
    assert submitted.json()['correct'] is True
    assert submitted.json()['correct_answer'] == '8'
    assert payload['custom_questions'][0]['explanation'] in submitted.json()['explanation']


def test_custom_questions_require_indices_logs_and_unique_options(client):
    teacher(client)
    payload = {
        'title': 'Custom question',
        'class_id': 'demo3',
        'topic_ids': ['binomial'],
        'questions_per_topic': 1,
        'difficulty': 'easy',
        'custom_questions': [{
            'statement': 'Which value is correct?',
            'options': ['2', '3', '4', '5'],
            'correct_option_index': 0,
            'explanation': 'The answer is 2.',
        }],
    }
    assert client.post('/api/tests/preview', json=payload).status_code == 422

    payload['topic_ids'] = ['indices_logs']
    payload['custom_questions'][0]['options'] = ['2', '2', '3', '4']
    assert client.post('/api/tests/preview', json=payload).status_code == 422


def test_indices_logs_preview_retries_a_duplicate_source_question(client, monkeypatch):
    from app import assessments
    from app.topics.development.indices_logs import manual as indices_manual

    teacher(client)
    monkeypatch.setenv('MATHROOT_INDICES_LOGS_MODE', 'manual')
    original = assessments.TOPICS['indices_logs'].generate_question
    first_question = indices_manual.generate_question('easy')
    calls = 0

    def generate_with_one_duplicate(difficulty):
        nonlocal calls
        calls += 1
        return first_question if calls <= 2 else original(difficulty)

    monkeypatch.setattr(assessments.TOPICS['indices_logs'], 'generate_question', generate_with_one_duplicate)
    response = client.post('/api/tests/preview', json={
        'title': 'Ten indices questions',
        'class_id': 'demo3',
        'topic_ids': ['indices_logs'],
        'questions_per_topic': 10,
        'difficulty': 'easy',
    })
    assert response.status_code == 200
    questions = response.json()['questions']
    assert len(questions) == 10
    assert len({question['source_expression'] for question in questions}) == 10


def test_insert_race_returns_original_answer(client, monkeypatch):
    from conftest import Query
    question = seed(client, 1)[0]; enroll(client)
    original = Query.execute
    raced = False
    def execute(query):
        nonlocal raced
        if query.name == 'mathroot_answers' and query.operation == 'insert' and not raced:
            raced = True
            original(query)  # The other request won the unique-key race.
            raise ValueError('duplicate key')
        return original(query)
    monkeypatch.setattr(Query, 'execute', execute)
    response = client.post('/api/tests/test-one/answers/submit', json={'question_id': question['id'], 'option_id': question['correct_option_id']})
    assert response.status_code == 200
    assert response.json()['correct']
    assert len(client.db['mathroot_answers']) == 1


def test_other_student_cannot_read_private_results(client):
    question = seed(client, 1)[0]; enroll(client)
    client.post('/api/tests/test-one/answers/submit', json={'question_id': question['id'], 'option_id': question['correct_option_id']})
    client.user['id'] = 'second-student'
    assert client.get('/api/tests/test-one/progress').status_code == 403
    assert client.get('/api/tests/test-one/students/student').status_code == 403
    enroll(client)
    own = client.get('/api/tests/test-one/progress').json()
    assert own['answers'] == [] and own['correct'] == 0
    assert client.get('/api/student/results').json() == []
